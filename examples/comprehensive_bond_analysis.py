"""
Example: Comprehensive bond analysis using the new architecture.
"""
from datetime import date
import pandas as pd
from loguru import logger

from quantfixed.models.bond import Bond
from quantfixed.curves.yield_curve import YieldCurve
from quantfixed.core.context import PricingContext, pricing_context
from quantfixed.analytics.bond_analytics import BondAnalytics
from quantfixed.market.yield_curve_loader import YieldCurveLoader


def main():
    logger.info("Starting comprehensive bond analysis")
    
    # 1. Create bond domain object
    bond = Bond(
        isin="US912828Z1",
        issue_date=date(2020, 1, 15),
        maturity_date=date(2030, 1, 15),
        coupon_rate=0.025,  # 2.5%
        frequency=2,
        day_count_convention="ACT/ACT"
    )
    
    # 2. Load market data
    as_of_date = date(2024, 1, 15)
    discount_curve = YieldCurveLoader.load_from_database(as_of_date, "USD_OIS_DISCOUNT")
    
    # 3. Create pricing context
    ctx = PricingContext(
        as_of_date=as_of_date,
        discount_curve=discount_curve,
        settlement_days=1
    )
    
    # 4. Calculate comprehensive analytics
    with pricing_context(ctx):
        analytics = BondAnalytics.comprehensive_analytics(bond)
    
    # 5. Display results
    print("\n" + "="*60)
    print(f"Bond Analytics for {bond.isin}")
    print("="*60)
    print(f"Clean Price:      ${analytics['pricing']['clean_price']:.4f}")
    print(f"Dirty Price:      ${analytics['pricing']['dirty_price']:.4f}")
    print(f"Accrued Interest: ${analytics['pricing']['accrued_interest']:.4f}")
    print(f"YTM:              {analytics['ytm']*100:.4f}%")
    print(f"Duration:         {analytics['duration']:.4f} years")
    print(f"Convexity:        {analytics['convexity']:.4f}")
    print(f"DV01:             ${analytics['dv01']:.6f}")
    print("="*60)
    
    # 6. Show cashflow schedule
    print("\nCashflow Schedule:")
    print(analytics['pricing']['cashflows'].to_string(index=False))


if __name__ == "__main__":
    main()