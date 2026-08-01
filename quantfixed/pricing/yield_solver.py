"""
Yield solving logic - separated concern.
"""
from datetime import date
from typing import Optional
import numpy as np
from scipy.optimize import brentq
from loguru import logger

from quantfixed.models.bond import Bond
from quantfixed.core.context import get_current_context
from quantfixed.core.schedule import generate_coupon_schedule
from quantfixed.pricing.bond_pricer import BondPricer


def solve_yield_to_maturity(
    bond: Bond,
    settlement_date: Optional[date] = None
) -> float:
    """
    Calculate Yield to Maturity using numerical solver.
    
    Args:
        bond: Bond domain object
        settlement_date: Optional settlement date
    
    Returns:
        Yield to maturity (annual, decimal)
    """
    ctx = get_current_context()
    if settlement_date is None:
        settlement_date = ctx.settlement_date
    
    # Get clean price
    result = BondPricer.price(bond, settlement_date)
    clean_price = result['clean_price']
    
    # Generate schedule
    schedule = generate_coupon_schedule(
        issue_date=bond.issue_date,
        maturity_date=bond.maturity_date,
        frequency=bond.frequency,
        calendar=bond.calendar,
        settlement_date=settlement_date
    )
    
    if not schedule.payment_dates:
        return 0.0
    
    # Define pricing equation
    def pricing_equation(ytm: float) -> float:
        """Calculate price given YTM."""
        pv = 0.0
        
        # Calculate time to each cashflow
        times = [(d - settlement_date).days / 365.25 for d in schedule.payment_dates]
        
        # Discount each cashflow
        for cf, t in zip(
            np.array(schedule.coupon_amounts) + np.array(schedule.principal_amounts),
            times
        ):
            pv += cf * np.exp(-ytm * t)
        
        return pv - clean_price
    
    # Solve for YTM
    try:
        ytm = brentq(pricing_equation, -0.05, 0.50)
    except ValueError as e:
        logger.error(f"Failed to calculate YTM for {bond.isin}: {e}")
        return 0.0
    
    return ytm