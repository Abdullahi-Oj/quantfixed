import pytest
from datetime import date
from quantfixed.models.bond import Bond

def test_bond_validation_fails_on_bad_dates():
    with pytest.raises(ValueError, match="Maturity date .* must be after issue date"):
        Bond(
            isin="US12345678",
            issue_date=date(2025, 1, 1),
            maturity_date=date(2020, 1, 1), # Invalid!
            coupon_rate=0.05,
            frequency=2
        )

def test_bond_validation_fails_on_bad_frequency():
    with pytest.raises(ValueError, match="Frequency must be one of"):
        Bond(
            isin="US12345678",
            issue_date=date(2020, 1, 1),
            maturity_date=date(2025, 1, 1),
            coupon_rate=0.05,
            frequency=3 # Invalid! (Must divide 12)
        )