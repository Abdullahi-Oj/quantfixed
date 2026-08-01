"""
Yield curve loading and management.
"""
from datetime import date
from typing import Dict, List
import numpy as np
from loguru import logger

from quantfixed.curves.yield_curve import YieldCurve


class YieldCurveLoader:
    """
    Loads and manages yield curves from various sources.
    """
    
    @staticmethod
    def load_from_database(as_of_date: date, curve_name: str) -> YieldCurve:
        """Load yield curve from database."""
        # In production, this would query PostgreSQL/TimescaleDB
        # For now, return a sample curve
        logger.info(f"Loading yield curve '{curve_name}' for {as_of_date}")
        
        pillars = np.array([0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30])
        zero_rates = np.array([0.0525, 0.0530, 0.0500, 0.0480, 0.0470, 
                               0.0460, 0.0455, 0.0450, 0.0460, 0.0465])
        discount_factors = np.exp(-zero_rates * pillars)
        
        return YieldCurve(
            as_of_date=as_of_date,
            pillars=pillars,
            discount_factors=discount_factors,
            zero_rates=zero_rates,
            currency="USD",
            curve_type="discount"
        )
    
    @staticmethod
    def load_multiple_curves(
        as_of_date: date,
        curve_names: List[str]
    ) -> Dict[str, YieldCurve]:
        """Load multiple yield curves."""
        curves = {}
        for name in curve_names:
            curves[name] = YieldCurveLoader.load_from_database(as_of_date, name)
        return curves