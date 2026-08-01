"""
Bond analytics - orchestration layer that coordinates multiple components.
"""
from datetime import date
from typing import Dict, Optional
import pandas as pd
from loguru import logger

from quantfixed.models.bond import Bond
from quantfixed.pricing.bond_pricer import BondPricer
from quantfixed.risk.duration import calculate_effective_duration
from quantfixed.risk.convexity import calculate_convexity
from quantfixed.risk.dv01 import calculate_dv01


class BondAnalytics:
    """
    Orchestrates comprehensive bond analytics.
    
    This class coordinates pricing, risk, and other calculations
    without embedding the logic directly.
    """
    
    @staticmethod
    def comprehensive_analytics(
        bond: Bond,
        settlement_date: Optional[date] = None
    ) -> Dict:
        """
        Calculate comprehensive analytics for a bond.
        
        Returns:
            Dictionary with all analytics
        """
        logger.info(f"Calculating comprehensive analytics for {bond.isin}")
        
        # Pricing
        pricing_result = BondPricer.price(bond, settlement_date)
        
        # Yield
        ytm = BondPricer.calculate_ytm(bond, settlement_date)
        
        # Risk metrics
        duration = calculate_effective_duration(bond)
        convexity = calculate_convexity(bond)
        dv01_result = calculate_dv01(bond)
        
        # Combine all results
        analytics = {
            "isin": bond.isin,
            "pricing": pricing_result,
            "ytm": ytm,
            "duration": duration,
            "convexity": convexity,
            "dv01": dv01_result["dv01"],
            "pv01": dv01_result["pv01"]
        }
        
        return analytics
    
    @staticmethod
    def create_summary_table(
        bonds: list[Bond],
        settlement_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Create a summary table for multiple bonds.
        
        Args:
            bonds: List of Bond objects
            settlement_date: Optional settlement date
        
        Returns:
            DataFrame with summary analytics
        """
        rows = []
        
        for bond in bonds:
            analytics = BondAnalytics.comprehensive_analytics(bond, settlement_date)
            
            row = {
                "ISIN": bond.isin,
                "Clean Price": analytics["pricing"]["clean_price"],
                "Dirty Price": analytics["pricing"]["dirty_price"],
                "YTM (%)": analytics["ytm"] * 100,
                "Duration": analytics["duration"],
                "Convexity": analytics["convexity"],
                "DV01": analytics["dv01"]
            }
            rows.append(row)
        
        return pd.DataFrame(rows)