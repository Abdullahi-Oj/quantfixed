"""
Market data management - first-class domain.
"""
from datetime import date
from typing import Dict, List, Optional
import pandas as pd
from dataclasses import dataclass


@dataclass
class MarketSnapshot:
    """
    Represents a complete market data snapshot at a point in time.
    """
    as_of_date: date
    quotes: Dict[str, 'Quote']
    yield_curves: Dict[str, 'YieldCurve']
    credit_spreads: Dict[str, float]
    
    def get_quote(self, isin: str) -> Optional['Quote']:
        """Get quote by ISIN."""
        return self.quotes.get(isin)
    
    def get_yield_curve(self, curve_name: str) -> Optional['YieldCurve']:
        """Get yield curve by name."""
        return self.yield_curves.get(curve_name)


@dataclass
class Quote:
    """
    Market quote for an instrument.
    """
    isin: str
    timestamp: date
    bid: Optional[float] = None
    ask: Optional[float] = None
    mid: Optional[float] = None
    yield_rate: Optional[float] = None
    spread: Optional[float] = None
    source: str = "manual"
    
    @property
    def best_price(self) -> float:
        """Get best available price (mid > ask > bid)."""
        if self.mid is not None:
            return self.mid
        elif self.ask is not None:
            return self.ask
        elif self.bid is not None:
            return self.bid
        else:
            raise ValueError(f"No price available for {self.isin}")