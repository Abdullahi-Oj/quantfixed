"""
Constants used throughout QuantFixed.
"""

# Day count conventions
DAY_COUNT_CONVENTIONS = [
    "ACT/360",
    "ACT/365",
    "30/360",
    "30E/360",
    "ACT/ACT",
    "ACT/ACT ICMA"
]

# Coupon frequencies
COUPON_FREQUENCIES = {
    "ANNUAL": 1,
    "SEMI_ANNUAL": 2,
    "QUARTERLY": 4,
    "MONTHLY": 12
}

# Business day conventions
BUSINESS_DAY_CONVENTIONS = [
    "Following",
    "ModifiedFollowing",
    "Preceding",
    "ModifiedPreceding"
]

# Calendar names
CALENDARS = [
    "USD",
    "EUR",
    "GBP",
    "JPY",
    "NYSE",
    "LSE",
    "TARGET"
]

# Currency codes
CURRENCIES = [
    "USD",
    "EUR",
    "GBP",
    "JPY",
    "CHF",
    "CAD",
    "AUD"
]