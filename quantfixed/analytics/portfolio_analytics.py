"""
Portfolio analytics - orchestration layer for portfolio-level calculations.
"""
from datetime import date
from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from loguru import logger

from quantfixed.models.bond import Bond
from quantfixed.portfolio.portfolio import Portfolio
from quantfixed.analytics.bond_analytics import BondAnalytics


class PortfolioAnalytics:
    """
    Orchestrates portfolio-level analytics.
    """
    
    @staticmethod
    def aggregate_risk_metrics(
        portfolio: Portfolio,
        settlement_date: Optional[date] = None
    ) -> Dict:
        """
        Aggregate risk metrics across the portfolio.
        
        Returns:
            Dictionary with portfolio-level risk metrics
        """
        logger.info(f"Aggregating risk metrics for portfolio with {len(portfolio.holdings)} holdings")
        
        total_market_value = 0.0
        total_dv01 = 0.0
        weighted_duration = 0.0
        weighted_convexity = 0.0
        
        for holding in portfolio.holdings:
            bond = holding.bond
            face_value = holding.face_value
            
            # Get bond analytics
            analytics = BondAnalytics.comprehensive_analytics(bond, settlement_date)
            
            # Calculate market value
            clean_price = analytics["pricing"]["clean_price"]
            market_value = clean_price * face_value / 100.0
            
            # Aggregate
            total_market_value += market_value
            total_dv01 += analytics["dv01"] * face_value / 100.0
            weighted_duration += analytics["duration"] * market_value
            weighted_convexity += analytics["convexity"] * market_value
        
        # Calculate weighted averages
        if total_market_value > 0:
            portfolio_duration = weighted_duration / total_market_value
            portfolio_convexity = weighted_convexity / total_market_value
        else:
            portfolio_duration = 0.0
            portfolio_convexity = 0.0
        
        return {
            "total_market_value": total_market_value,
            "total_dv01": total_dv01,
            "portfolio_duration": portfolio_duration,
            "portfolio_convexity": portfolio_convexity,
            "num_holdings": len(portfolio.holdings)
        }
    
    @staticmethod
    def create_holdings_report(
        portfolio: Portfolio,
        settlement_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Create detailed holdings report.
        
        Returns:
            DataFrame with detailed holdings information
        """
        rows = []
        
        for holding in portfolio.holdings:
            bond = holding.bond
            analytics = BondAnalytics.comprehensive_analytics(bond, settlement_date)
            
            clean_price = analytics["pricing"]["clean_price"]
            market_value = clean_price * holding.face_value / 100.0
            
            row = {
                "ISIN": bond.isin,
                "Face Value": holding.face_value,
                "Clean Price": clean_price,
                "Market Value": market_value,
                "YTM (%)": analytics["ytm"] * 100,
                "Duration": analytics["duration"],
                "DV01": analytics["dv01"] * holding.face_value / 100.0,
                "Weight (%)": (market_value / portfolio.total_market_value(settlement_date)) * 100
            }
            rows.append(row)
        
        return pd.DataFrame(rows)