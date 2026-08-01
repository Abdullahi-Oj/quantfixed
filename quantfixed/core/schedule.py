"""
Core Infrastructure: Cashflow Schedule Generation.
Consumes the Bond Domain Model.
"""
from datetime import date
from typing import List
from dataclasses import dataclass
from dateutil.relativedelta import relativedelta
from loguru import logger

from quantfixed.models.bond import Bond
from quantfixed.core.day_count import get_day_count

@dataclass
class Cashflow:
    payment_date: date
    year_fraction: float
    coupon_amount: float
    principal_amount: float

def generate_unadjusted_dates(bond: Bond) -> List[date]:
    """Generate raw coupon dates without holiday adjustments."""
    dates = []
    months_per_period = 12 // bond.frequency
    
    # We generate backwards from maturity to ensure the final date aligns perfectly
    current_date = bond.maturity_date
    while current_date > bond.issue_date:
        dates.append(current_date)
        current_date = current_date - relativedelta(months=months_per_period)
        
    dates.reverse()
    return dates

def generate_schedule(bond: Bond, settlement_date: date) -> List[Cashflow]:
    """
    Generates the future cashflow schedule for a Bond.
    Filters out past cashflows based on the settlement date.
    """
    logger.debug(f"Generating schedule for {bond.isin} settling on {settlement_date}")
    
    day_counter = get_day_count(bond.day_count_convention, bond.frequency)
    unadjusted_dates = generate_unadjusted_dates(bond)
    
    # Validation: Ensure no duplicate dates (can happen with weird short stubs)
    if len(set(unadjusted_dates)) != len(unadjusted_dates):
        raise ValueError(f"Duplicate coupon dates generated for {bond.isin}. Check issue/maturity alignment.")
        
    schedule = []
    prev_date = bond.issue_date
    
    for pay_date in unadjusted_dates:
        # Note: In production, apply Business Day Calendar adjustment here (Modified Following)
        adjusted_pay_date = pay_date 
        
        # Filter: Only include future cashflows
        if adjusted_pay_date <= settlement_date:
            prev_date = adjusted_pay_date
            continue
            
        # Calculate amounts
        yf = day_counter.year_fraction(prev_date, adjusted_pay_date)
        coupon = bond.face_value * bond.coupon_rate * yf
        principal = bond.face_value if adjusted_pay_date == bond.maturity_date else 0.0
        
        schedule.append(Cashflow(
            payment_date=adjusted_pay_date,
            year_fraction=yf,
            coupon_amount=coupon,
            principal_amount=principal
        ))
        
        prev_date = adjusted_pay_date
        
    return schedule