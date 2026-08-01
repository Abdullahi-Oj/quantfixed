"""
Floating Rate Note domain object.
"""
from datetime import date
from dataclasses import dataclass
from typing import Optional


@dataclass
class FloatingRateNote:
    """
    Floating Rate Note (FRN) definition.
    """
    isin: str
    issue_date: date
    maturity_date: date
    spread: float  # Fixed spread over reference rate (decimal)
    face_value: float = 100.0
    frequency: int = 4  # Typically quarterly
    reference_curve: str = "USD_SOFR_PROJECTION"
    day_count_convention: str = "ACT/360"
    calendar: str = "USD"
    issuer_id: Optional[str] = None
    currency: str = "USD"
    
    def __post_init__(self):
        if self.issuer_id is None:
            self.issuer_id = self.isin