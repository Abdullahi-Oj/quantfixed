"""
Bond pricing logic - separated from the Bond model.
"""
from datetime import date
from typing import Dict, Optional
import pandas as pd
import numpy as np
from loguru import logger

from quantfixed.models.bond import Bond
from quantfixed.core.context import get_current_context
from quantfixed.core.schedule import generate_coupon_schedule
from quantfixed.pricing.accrued_interest import calculate_accrued_interest
from quantfixed.pricing.yield_solver import solve_yield_to_maturity


class BondPricer:
    """
    Prices vanilla fixed-rate bonds.
    
    This class contains ONLY pricing logic, not the bond definition.
    """
    
    @staticmethod
    def price(bond: Bond, settlement_date: Optional[date] = None) -> Dict:
        """
        Price a bond using current pricing context.
        
        Args:
            bond: Bond domain object
            settlement_date: Optional settlement date
        
        Returns:
            Dictionary with pricing results
        """
        ctx = get_current_context()
        if settlement_date is None:
            settlement_date = ctx.settlement_date
        
        # Generate cashflow schedule
        schedule = generate_coupon_schedule(
            issue_date=bond.issue_date,
            maturity_date=bond.maturity_date,
            frequency=bond.frequency,
            calendar=bond.calendar,
            settlement_date=settlement_date
        )
        
        if not schedule.payment_dates:
            logger.warning(f"QuantFixed: No future cashflows for bond {bond.isin}")
            return {
                "isin": bond.isin,
                "clean_price": 0.0,
                "dirty_price": 0.0,
                "accrued_interest": 0.0,
                "cashflows": pd.DataFrame()
            }
        
        # Get discount factors
        tenors = [(d - ctx.as_of_date).days / 365.25 for d in schedule.payment_dates]
        discount_factors = ctx.discount_curve.get_discount_factors(np.array(tenors))
        
        # Apply credit spread
        credit_spread = ctx.get_credit_spread(bond.issuer_id)
        if credit_spread != 0:
            discount_factors = discount_factors * np.exp(-credit_spread * np.array(tenors))
        
        # Calculate PV of cashflows
        pv_coupons = np.sum(np.array(schedule.coupon_amounts) * discount_factors)
        pv_principal = np.sum(np.array(schedule.principal_amounts) * discount_factors)
        dirty_price = pv_coupons + pv_principal
        
        # Calculate accrued interest
        accrued_interest = calculate_accrued_interest(
            bond=bond,
            settlement_date=settlement_date,
            schedule=schedule
        )
        
        # Clean price
        clean_price = dirty_price - accrued_interest
        
        # Create cashflow DataFrame
        cashflows_df = pd.DataFrame({
            "payment_date": schedule.payment_dates,
            "tenor": tenors,
            "coupon": schedule.coupon_amounts,
            "principal": schedule.principal_amounts,
            "discount_factor": discount_factors,
            "pv": (np.array(schedule.coupon_amounts) + np.array(schedule.principal_amounts)) * discount_factors
        })
        
        result = {
            "isin": bond.isin,
            "clean_price": clean_price,
            "dirty_price": dirty_price,
            "accrued_interest": accrued_interest,
            "cashflows": cashflows_df,
            "settlement_date": settlement_date,
            "as_of_date": ctx.as_of_date
        }
        
        logger.debug(f"QuantFixed: Priced {bond.isin}: Clean={clean_price:.4f}, Dirty={dirty_price:.4f}")
        
        return result
    
    @staticmethod
    def calculate_ytm(bond: Bond, settlement_date: Optional[date] = None) -> float:
        """Calculate Yield to Maturity."""
        return solve_yield_to_maturity(bond, settlement_date)