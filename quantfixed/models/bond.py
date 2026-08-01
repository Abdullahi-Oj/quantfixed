"""
Domain Model: Vanilla Fixed-Rate Bond.
Uses Pydantic for strict, fail-fast validation.
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class Bond(BaseModel):
    """
    Represents a vanilla fixed-rate bond.
    Contains NO pricing logic, only state and validation.
    """
    isin: str = Field(..., min_length=9, max_length=12, description="ISIN identifier")
    issue_date: date = Field(..., description="Date the bond was issued")
    maturity_date: date = Field(..., description="Date the bond matures")
    coupon_rate: float = Field(..., ge=0.0, le=1.0, description="Annual coupon rate (decimal)")
    face_value: float = Field(100.0, gt=0.0, description="Face/Par value")
    frequency: int = Field(2, ge=1, le=12, description="Coupon payments per year")
    day_count_convention: str = Field("ACT/ACT", description="Day count fraction method")
    calendar: str = Field("USD", description="Business day calendar")
    issuer_id: Optional[str] = None
    currency: str = Field("USD", min_length=3, max_length=3)

    @model_validator(mode='after')
    def validate_dates_and_frequency(self) -> 'Bond':
        """Ensure chronological dates and valid annual frequencies."""
        if self.maturity_date <= self.issue_date:
            raise ValueError(f"Maturity date ({self.maturity_date}) must be after issue date ({self.issue_date})")
        
        valid_frequencies = {1, 2, 4, 12}
        if self.frequency not in valid_frequencies:
            raise ValueError(f"Frequency must be one of {valid_frequencies} (Annual, Semi, Quar, Month)")
            
        if 12 % self.frequency != 0:
             raise ValueError("Frequency must evenly divide 12 months.")
             
        return self

    @property
    def tenor_years(self) -> float:
        """Calculate tenor in years from issue to maturity."""
        return (self.maturity_date - self.issue_date).days / 365.25
    
    @property
    def is_matured(self) -> bool:
        """Check if bond has matured (as of today)."""
        return self.maturity_date < date.today()
    
    @property
    def months_per_period(self) -> int:
        """Helper property for schedule generation."""
        return 12 // self.frequency