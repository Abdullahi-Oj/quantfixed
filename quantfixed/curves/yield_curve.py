"""
Phase 2A: Yield Curve Framework
Single source of truth: Zero rates.
Discount factors are derived on demand.
"""
import logging
from datetime import date
from typing import Union, Optional, Literal
import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline
from pydantic import BaseModel, Field, model_validator, ConfigDict, PrivateAttr

logger = logging.getLogger(__name__)

from quantfixed.core.day_count import get_day_count, DayCount


ExtrapolationPolicy = Literal["flat_zero", "flat_forward", "natural"]


class YieldCurve(BaseModel):
    """
    Immutable yield curve representation.
    
    Canonical representation: Zero rates (continuously compounded).
    Discount factors are derived on demand to prevent state inconsistency.
    """
    model_config = ConfigDict(
        frozen=True,
        arbitrary_types_allowed=True
    )

    as_of_date: date = Field(..., description="Curve calibration date")
    pillars: list[float] = Field(..., description="Tenors in years (strictly increasing)")
    zero_rates: list[float] = Field(..., description="Continuously compounded zero rates")
    currency: str = Field("USD", min_length=3, max_length=3)
    day_count_convention: str = Field("ACT/365", description="Day count for date-to-tenor conversion")
    extrapolation: ExtrapolationPolicy = Field("flat_zero", description="Extrapolation method beyond max pillar")
    allow_negative_rates: bool = Field(False, description="Allow negative zero rates (for certain markets)")
    
    _zero_interp: Optional[CubicSpline] = PrivateAttr(default=None)
    _day_counter: Optional[DayCount] = PrivateAttr(default=None)
    _pillars: list[float] = PrivateAttr(default=[])
    _zero_rates: list[float] = PrivateAttr(default=[])

    @model_validator(mode='after')
    def validate_curve_integrity(self) -> 'YieldCurve':
        """Comprehensive validation to ensure mathematical soundness."""
        if len(self.pillars) != len(self.zero_rates):
            raise ValueError("Pillars and zero_rates must have the same length")
        
        if len(self.pillars) < 2:
            raise ValueError("Curve must have at least 2 pillars")
        
        for i in range(1, len(self.pillars)):
            if self.pillars[i] <= self.pillars[i-1]:
                raise ValueError(
                    f"Pillars must be strictly increasing. "
                    f"Found {self.pillars[i-1]} >= {self.pillars[i]} at index {i}"
                )
        
        if any(p < 0 for p in self.pillars):
            raise ValueError("Pillars must be non-negative")
        
        if not self.allow_negative_rates:
            for r, t in zip(self.zero_rates, self.pillars):
                if t > 0:
                    df = np.exp(-r * t)
                    if df > 1.0001:
                        raise ValueError(
                            f"Discount factor {df:.6f} > 1.0 at tenor {t:.2f} "
                            f"(zero rate {r:.4f}). This implies arbitrage. "
                            f"Set allow_negative_rates=True if this is intentional."
                        )
        
        for i in range(1, len(self.pillars)):
            t1, t2 = self.pillars[i-1], self.pillars[i]
            r1, r2 = self.zero_rates[i-1], self.zero_rates[i]
            
            if t2 > t1:
                fwd = (r2 * t2 - r1 * t1) / (t2 - t1)
                if fwd < -0.50:
                    raise ValueError(
                        f"Implied forward rate {fwd:.4f} between {t1:.2f} and {t2:.2f} "
                        f"is below -50%. This suggests inconsistent input data."
                    )
        
        return self

    def model_post_init(self, __context):
        """Build interpolation and day count after validation."""
        pillars = list(self.pillars)
        zero_rates = list(self.zero_rates)
        
        if not pillars or pillars[0] > 0.0:
            pillars = [0.0] + pillars
            zero_rates = [zero_rates[0] if zero_rates else 0.0] + zero_rates
        
        self._zero_interp = CubicSpline(pillars, zero_rates)
        self._day_counter = get_day_count(self.day_count_convention, frequency=2)
        
        object.__setattr__(self, '_pillars', pillars)
        object.__setattr__(self, '_zero_rates', zero_rates)

    def _get_tenor(self, t_or_date: Union[float, date]) -> float:
        """Convert date to year fraction using the curve's day count convention."""
        if isinstance(t_or_date, date):
            return self._day_counter.year_fraction(self.as_of_date, t_or_date)
        return float(t_or_date)

    def get_discount_factor(self, t_or_date: Union[float, date]) -> float:
        """Get discount factor for a tenor or date."""
        t = self._get_tenor(t_or_date)
        if t <= 0:
            return 1.0
        
        r = self._interpolate_zero_rate(t)
        return float(np.exp(-r * t))

    def get_zero_rate(self, t_or_date: Union[float, date]) -> float:
        """Get continuously compounded zero rate for a tenor or date."""
        t = self._get_tenor(t_or_date)
        if t <= 0:
            return 0.0
        return self._interpolate_zero_rate(t)

    def _interpolate_zero_rate(self, t: float) -> float:
        """Internal interpolation with extrapolation policy."""
        max_pillar = self._pillars[-1]
        
        if t > max_pillar:
            logger.warning(f"Extrapolating yield curve beyond max pillar {max_pillar:.2f} for tenor {t:.2f}")
            if self.extrapolation == "flat_zero":
                return self._zero_rates[-1]
            elif self.extrapolation == "flat_forward":
                return self._zero_rates[-1]
            else:
                return float(self._zero_interp(t))
        
        return float(self._zero_interp(t))

    def get_forward_rate(self, t1: Union[float, date], t2: Union[float, date]) -> float:
        """Get implied forward rate between t1 and t2."""
        t1_val = self._get_tenor(t1)
        t2_val = self._get_tenor(t2)
        
        if t1_val >= t2_val:
            raise ValueError(f"t1 ({t1_val:.4f}) must be strictly less than t2 ({t2_val:.4f})")
        
        r1 = self.get_zero_rate(t1_val)
        r2 = self.get_zero_rate(t2_val)
        
        fwd = (r2 * t2_val - r1 * t1_val) / (t2_val - t1_val)
        return float(fwd)

    def bump(self, bps: float) -> 'YieldCurve':
        """Create a parallel-shifted version of this curve."""
        shift = bps / 10000.0
        new_zeros = [z + shift for z in self.zero_rates]
        
        return YieldCurve(
            as_of_date=self.as_of_date,
            pillars=self.pillars.copy(),
            zero_rates=new_zeros,
            currency=self.currency,
            day_count_convention=self.day_count_convention,
            extrapolation=self.extrapolation,
            allow_negative_rates=self.allow_negative_rates
        )

    def min_tenor(self) -> float:
        """Get minimum tenor of the curve."""
        return self._pillars[0]

    def max_tenor(self) -> float:
        """Get maximum tenor of the curve."""
        return self._pillars[-1]

    def discount(self, target_date: date) -> float:
        """Alias for get_discount_factor with date."""
        return self.get_discount_factor(target_date)

    def zero(self, target_date: date) -> float:
        """Alias for get_zero_rate with date."""
        return self.get_zero_rate(target_date)

    def forward(self, t1: Union[float, date], t2: Union[float, date]) -> float:
        """Alias for get_forward_rate."""
        return self.get_forward_rate(t1, t2)

    def to_dataframe(self) -> pd.DataFrame:
        """Export curve to DataFrame for analysis."""
        data = {
            "tenor": self._pillars,
            "zero_rate": self._zero_rates,
            "discount_factor": [np.exp(-r * t) for r, t in zip(self._zero_rates, self._pillars)]
        }
        return pd.DataFrame(data)