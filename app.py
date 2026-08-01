from datetime import date

import pandas as pd
import streamlit as st

from quantfixed.core.schedule import generate_schedule
from quantfixed.curves.yield_curve import YieldCurve
from quantfixed.models.bond import Bond


st.set_page_config(page_title="QuantFixed", page_icon="📈", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; }
    div[data-testid="stMetricValue"] { font-size: 1.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def parse_numeric_list(raw_value: str) -> list[float]:
    parts = [p.strip() for p in raw_value.split(",") if p.strip()]
    if not parts:
        raise ValueError("Provide at least one numeric value.")
    return [float(part) for part in parts]


st.title("QuantFixed")
st.caption("Bond analytics, curve interpolation, and cashflow workspace")

with st.sidebar:
    st.header("Curve setup")
    as_of_date = st.date_input("Curve as-of date", value=date(2024, 1, 15))
    pillars_input = st.text_input("Pillars", value="0.5, 1.0, 2.0, 5.0, 10.0, 30.0")
    zero_rates_input = st.text_input("Zero rates", value="0.050, 0.048, 0.045, 0.042, 0.043, 0.045")
    currency = st.selectbox("Currency", ["USD", "EUR", "GBP"], index=0)
    day_count_convention = st.selectbox("Day count", ["ACT/365", "ACT/ACT"], index=0)
    extrapolation = st.selectbox("Extrapolation policy", ["flat_zero", "flat_forward", "natural"])
    allow_negative_rates = st.toggle("Allow negative rates", value=False)
    bps_shift = st.slider("Parallel curve bump (bps)", min_value=-200, max_value=200, value=0, step=5)
    settlement_date = st.date_input("Settlement date", value=date(2024, 1, 15))

    st.header("Bond setup")
    bond_isin = st.text_input("ISIN", value="US0000000001")
    issue_date = st.date_input("Issue date", value=date(2024, 1, 15))
    maturity_date = st.date_input("Maturity date", value=date(2034, 1, 15))
    coupon_rate = st.number_input("Coupon rate", min_value=0.0, max_value=1.0, value=0.05, step=0.005)
    face_value = st.number_input("Face value", min_value=1.0, max_value=10000.0, value=100.0, step=1.0)
    frequency = st.selectbox("Coupon frequency", [1, 2, 4, 12], index=1)

try:
    pillars = parse_numeric_list(pillars_input)
    zero_rates = parse_numeric_list(zero_rates_input)
    if len(pillars) != len(zero_rates):
        raise ValueError("Pillars and zero rates must contain the same number of values.")

    base_curve = YieldCurve(
        as_of_date=as_of_date,
        pillars=pillars,
        zero_rates=zero_rates,
        currency=currency,
        day_count_convention=day_count_convention,
        extrapolation=extrapolation,
        allow_negative_rates=allow_negative_rates,
    )
    scenario_curve = base_curve.bump(bps_shift)

    bond = Bond(
        isin=bond_isin,
        issue_date=issue_date,
        maturity_date=maturity_date,
        coupon_rate=coupon_rate,
        face_value=face_value,
        frequency=frequency,
        day_count_convention="ACT/ACT",
        calendar="USD",
        currency=currency,
    )

    schedule = generate_schedule(bond, settlement_date)
    schedule_df = pd.DataFrame(
        [
            {
                "payment_date": item.payment_date,
                "year_fraction": round(item.year_fraction, 6),
                "coupon_amount": round(item.coupon_amount, 6),
                "principal_amount": round(item.principal_amount, 6),
            }
            for item in schedule
        ]
    )

    price_rows = []
    for item in schedule:
        discount_factor = scenario_curve.get_discount_factor(item.payment_date)
        present_value = discount_factor * (item.coupon_amount + item.principal_amount)
        price_rows.append(
            {
                "payment_date": item.payment_date,
                "discount_factor": round(discount_factor, 6),
                "pv": round(present_value, 6),
            }
        )

    price_df = pd.DataFrame(price_rows)
    dirty_price = float(price_df["pv"].sum()) if not price_df.empty else 0.0

    curve_df = scenario_curve.to_dataframe()
    curve_chart = curve_df.set_index("tenor")

except Exception as exc:
    st.error(f"Unable to build curve or bond view: {exc}")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Bond tenor", f"{bond.tenor_years:.2f} years")
with col2:
    st.metric("Coupon", f"{bond.coupon_rate:.2%}")
with col3:
    st.metric("Currency", bond.currency)
with col4:
    st.metric("Maturity", "Active" if not bond.is_matured else "Matured")

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Yield curve")
    st.line_chart(curve_chart[["zero_rate"]])
    st.dataframe(curve_df, use_container_width=True)

    tenor = st.slider("Tenor lookup", min_value=0.0, max_value=30.0, value=2.0, step=0.25)
    st.metric("Zero rate", f"{scenario_curve.get_zero_rate(tenor):.4%}")
    st.metric("Discount factor", f"{scenario_curve.get_discount_factor(tenor):.4f}")

with right_col:
    st.subheader("Bond snapshot")
    pd.DataFrame(
        [
            {
                "ISIN": bond.isin,
                "Issue date": bond.issue_date,
                "Maturity date": bond.maturity_date,
                "Settlement date": settlement_date,
                "Face value": bond.face_value,
                "Frequency": bond.frequency,
                "Curve bump": f"{bps_shift} bps",
            }
        ]
    )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "ISIN": bond.isin,
                    "Issue date": bond.issue_date,
                    "Maturity date": bond.maturity_date,
                    "Settlement date": settlement_date,
                    "Face value": bond.face_value,
                    "Frequency": bond.frequency,
                    "Curve bump": f"{bps_shift} bps",
                }
            ]
        ),
        use_container_width=True,
    )

    st.subheader("Pricing summary")
    st.metric("Dirty price", f"{dirty_price:.4f}")
    if not price_df.empty:
        st.dataframe(price_df, use_container_width=True)

st.subheader("Cashflow schedule")
if schedule_df.empty:
    st.info("No future cashflows remain after the selected settlement date.")
else:
    st.dataframe(schedule_df, use_container_width=True)

st.subheader("Forward-rate example")
forward = scenario_curve.get_forward_rate(1.0, 2.0)
st.metric("1y→2y implied forward", f"{forward:.4%}")

st.info("This page combines the QuantFixed yield-curve model, bond domain model, and cashflow schedule generation into a single interactive dashboard.")
