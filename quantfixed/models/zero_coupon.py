"""
Zero-coupon bond domain object.
"""
from datetime import date
from dataclasses import dataclass
from typing import Optional


@dataclass
class ZeroCouponBond:
    """
    Zero-coupon bond definition.
    """
    isin: str
    issue_date: date
    maturity_date: date
    face_value: float = 100.0
    issuer_id: Optional[str] = None
    currency: str = "USD"
    
    def __post_init__(self):
        if self.issuer_id is None:
            self.issuer_id = self.isin