"""
Accrued interest calculation - separated concern.
"""
from datetime import date
from quantfixed.models.bond import Bond
from quantfixed.core.day_count import get_day_count_convention


def calculate_accrued_interest(
    bond: Bond,
    settlement_date: date,
    schedule
) -> float:
    """
    Calculate accrued interest from last coupon date to settlement date.
    
    Args:
        bond: Bond domain object
        settlement_date: Settlement date
        schedule: Generated coupon schedule
    
    Returns:
        Accrued interest per 100 face value
    """
    if not schedule.payment_dates:
        return 0.0
    
    # Find the previous coupon date
    all_dates = [bond.issue_date] + schedule.payment_dates
    prev_coupon_date = None
    
    for d in all_dates:
        if d <= settlement_date:
            prev_coupon_date = d
        else:
            break
    
    if prev_coupon_date is None:
        return 0.0
    
    # Calculate accrued interest
    day_count = get_day_count_convention(bond.day_count_convention, bond.frequency)
    yf = day_count.year_fraction(prev_coupon_date, settlement_date)
    accrued = bond.face_value * bond.coupon_rate * yf
    
    return accrued