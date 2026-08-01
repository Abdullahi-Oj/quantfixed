"""
Comprehensive test suite for YieldCurve (Phase 2A).
Tests interpolation, validation, forward rates, and edge cases.
"""
import pytest
import numpy as np
from datetime import date
from quantfixed.curves.yield_curve import YieldCurve


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def sample_curve():
    """Standard USD yield curve for testing."""
    return YieldCurve(
        as_of_date=date(2024, 1, 15),
        pillars=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0],
        zero_rates=[0.050, 0.048, 0.045, 0.042, 0.043, 0.045],
        currency="USD",
        day_count_convention="ACT/365"
    )


# ============================================================================
# Construction & Validation Tests
# ============================================================================

class TestYieldCurveValidation:
    """Test that invalid curves are rejected at construction."""

    def test_valid_construction(self, sample_curve):
        """Valid curve should construct successfully."""
        assert sample_curve is not None
        assert len(sample_curve.pillars) == 6

    def test_mismatched_lengths_fails(self):
        """Pillars and zero_rates must have same length."""
        with pytest.raises(ValueError, match="same length|doesn't match"):
            YieldCurve(
                as_of_date=date(2024, 1, 15),
                pillars=[1.0, 2.0],
                zero_rates=[0.05]
            )

    def test_non_increasing_pillars_fails(self):
        """Pillars must be strictly increasing."""
        with pytest.raises(ValueError, match="strictly increasing"):
            YieldCurve(
                as_of_date=date(2024, 1, 15),
                pillars=[1.0, 0.5, 2.0],
                zero_rates=[0.05, 0.04, 0.06]
            )

    def test_duplicate_pillars_fails(self):
        """Duplicate pillars must fail."""
        with pytest.raises(ValueError, match="strictly increasing"):
            YieldCurve(
                as_of_date=date(2024, 1, 15),
                pillars=[1.0, 1.0, 2.0],
                zero_rates=[0.05, 0.05, 0.06]
            )

    def test_negative_pillars_fails(self):
        """Negative tenors are not allowed."""
        with pytest.raises(ValueError, match="non-negative"):
            YieldCurve(
                as_of_date=date(2024, 1, 15),
                pillars=[-0.5, 1.0],
                zero_rates=[0.05, 0.06]
            )

    def test_arbitrage_positive_df_fails(self):
        """Discount factor > 1 implies arbitrage (negative rate without flag)."""
        with pytest.raises(ValueError, match="arbitrage"):
            YieldCurve(
                as_of_date=date(2024, 1, 15),
                pillars=[1.0, 2.0],
                zero_rates=[-0.05, 0.06]
            )

    def test_allow_negative_rates_flag(self):
        """With allow_negative_rates=True, negative rates are permitted."""
        curve = YieldCurve(
            as_of_date=date(2024, 1, 15),
            pillars=[1.0, 2.0],
            zero_rates=[-0.01, 0.02],
            allow_negative_rates=True
        )
        assert curve.get_zero_rate(1.0) == -0.01

    def test_minimum_two_pillars_required(self):
        """Curve must have at least 2 pillars."""
        with pytest.raises(ValueError, match="at least 2 pillars"):
            YieldCurve(
                as_of_date=date(2024, 1, 15),
                pillars=[1.0],
                zero_rates=[0.05]
            )


# ============================================================================
# Interpolation Tests
# ============================================================================

class TestYieldCurveInterpolation:
    """Test interpolation accuracy and behavior."""

    def test_exact_pillar_query(self, sample_curve):
        """Querying at exact pillar should return exact value."""
        assert sample_curve.get_zero_rate(1.0) == pytest.approx(0.048, abs=1e-10)
        assert sample_curve.get_zero_rate(5.0) == pytest.approx(0.042, abs=1e-10)

    def test_interpolation_between_pillars(self, sample_curve):
        """Interpolated values should be between adjacent pillars."""
        r_1y = sample_curve.get_zero_rate(1.0)
        r_2y = sample_curve.get_zero_rate(2.0)
        r_1_5y = sample_curve.get_zero_rate(1.5)
        
        assert 0.044 < r_1_5y < 0.049

    def test_t_zero_returns_zero_rate(self, sample_curve):
        """At t=0, zero rate should be 0."""
        assert sample_curve.get_zero_rate(0.0) == 0.0

    def test_t_zero_returns_df_one(self, sample_curve):
        """At t=0, discount factor should be 1."""
        assert sample_curve.get_discount_factor(0.0) == 1.0

    def test_discount_factor_monotonicity(self, sample_curve):
        """Discount factors should decrease with tenor (for positive rates)."""
        dfs = [sample_curve.get_discount_factor(t) for t in [0.5, 1.0, 2.0, 5.0, 10.0]]
        for i in range(1, len(dfs)):
            assert dfs[i] < dfs[i-1], f"DF not decreasing at index {i}"

    def test_date_based_query(self, sample_curve):
        """Querying by date should match tenor query."""
        target_date = date(2026, 1, 15)
        df_by_date = sample_curve.get_discount_factor(target_date)
        df_by_tenor = sample_curve.get_discount_factor(2.0)
        
        assert df_by_date == pytest.approx(df_by_tenor, abs=0.001)


# ============================================================================
# Extrapolation Tests
# ============================================================================

class TestYieldCurveExtrapolation:
    """Test extrapolation behavior beyond max pillar."""

    def test_flat_zero_extrapolation(self, sample_curve):
        """Flat zero extrapolation should use last pillar's rate."""
        max_tenor = sample_curve.max_tenor()
        r_max = sample_curve.get_zero_rate(max_tenor)
        
        r_extrap = sample_curve.get_zero_rate(50.0)
        
        assert r_extrap == pytest.approx(r_max, abs=1e-10)

    def test_extrapolation_warning_logged(self, sample_curve, caplog):
        """Extrapolation should log a warning."""
        import logging
        with caplog.at_level(logging.WARNING):
            sample_curve.get_discount_factor(50.0)
        
        assert any("Extrapolating" in record.message for record in caplog.records)


# ============================================================================
# Forward Rate Tests
# ============================================================================

class TestYieldCurveForwardRates:
    """Test forward rate calculations."""

    def test_forward_rate_formula(self, sample_curve):
        """Forward rate should match analytical formula."""
        t1, t2 = 1.0, 2.0
        r1 = sample_curve.get_zero_rate(t1)
        r2 = sample_curve.get_zero_rate(t2)
        
        expected_fwd = (r2 * t2 - r1 * t1) / (t2 - t1)
        actual_fwd = sample_curve.get_forward_rate(t1, t2)
        
        assert actual_fwd == pytest.approx(expected_fwd, abs=1e-10)

    def test_forward_rate_t1_equals_t2_fails(self, sample_curve):
        """Forward rate with t1 >= t2 should fail."""
        with pytest.raises(ValueError, match="strictly less"):
            sample_curve.get_forward_rate(2.0, 2.0)

    def test_forward_rate_t1_greater_than_t2_fails(self, sample_curve):
        """Forward rate with t1 > t2 should fail."""
        with pytest.raises(ValueError, match="strictly less"):
            sample_curve.get_forward_rate(3.0, 2.0)

    def test_1y1y_forward_rate(self, sample_curve):
        """Test 1-year forward rate starting in 1 year."""
        fwd = sample_curve.get_forward_rate(1.0, 2.0)
        
        assert 0.03 < fwd < 0.06


# ============================================================================
# Bump & Scenario Tests
# ============================================================================

class TestYieldCurveBump:
    """Test parallel shift functionality."""

    def test_parallel_bump_100bps(self, sample_curve):
        """100 bps bump should shift all rates by 0.01."""
        bumped = sample_curve.bump(100)
        
        for orig, new in zip(sample_curve.zero_rates, bumped.zero_rates):
            assert new == pytest.approx(orig + 0.01, abs=1e-10)

    def test_negative_bump(self, sample_curve):
        """Negative bump should decrease rates."""
        bumped = sample_curve.bump(-50)
        
        for orig, new in zip(sample_curve.zero_rates, bumped.zero_rates):
            assert new == pytest.approx(orig - 0.005, abs=1e-10)

    def test_bump_preserves_pillars(self, sample_curve):
        """Bumping should not change pillars."""
        bumped = sample_curve.bump(100)
        assert bumped.pillars == sample_curve.pillars

    def test_bump_creates_new_object(self, sample_curve):
        """Bump should return a new object (immutability)."""
        bumped = sample_curve.bump(100)
        assert bumped is not sample_curve


# ============================================================================
# Convenience Method Tests
# ============================================================================

class TestYieldCurveConvenience:
    """Test convenience methods."""

    def test_min_max_tenor(self, sample_curve):
        """Min and max tenor should match pillars."""
        assert sample_curve.min_tenor() == 0.0
        assert sample_curve.max_tenor() == 30.0

    def test_to_dataframe(self, sample_curve):
        """to_dataframe should return valid DataFrame."""
        df = sample_curve.to_dataframe()
        
        assert len(df) == len(sample_curve._pillars)
        assert "tenor" in df.columns
        assert "zero_rate" in df.columns
        assert "discount_factor" in df.columns

    def test_alias_methods(self, sample_curve):
        """Alias methods should match full methods."""
        target_date = date(2026, 1, 15)
        
        assert sample_curve.discount(target_date) == sample_curve.get_discount_factor(target_date)
        assert sample_curve.zero(target_date) == sample_curve.get_zero_rate(target_date)
        assert sample_curve.forward(1.0, 2.0) == sample_curve.get_forward_rate(1.0, 2.0)


# ============================================================================
# Immutability Tests
# ============================================================================

class TestYieldCurveImmutability:
    """Test that curve is immutable after creation."""

    def test_cannot_modify_pillars(self, sample_curve):
        """Cannot modify pillars after creation."""
        with pytest.raises(Exception):
            sample_curve.pillars = [1.0, 2.0]

    def test_cannot_modify_zero_rates(self, sample_curve):
        """Cannot modify zero_rates after creation."""
        with pytest.raises(Exception):
            sample_curve.zero_rates = [0.05, 0.06]


# ============================================================================
# Integration Tests
# ============================================================================

class TestYieldCurveIntegration:
    """Integration tests combining multiple features."""

    def test_full_workflow(self):
        """Test complete workflow: create, query, bump, compare."""
        curve = YieldCurve(
            as_of_date=date(2024, 1, 15),
            pillars=[1.0, 5.0, 10.0],
            zero_rates=[0.04, 0.045, 0.05]
        )
        
        df_5y = curve.get_discount_factor(5.0)
        assert 0.7 < df_5y < 0.9
        
        bumped = curve.bump(100)
        df_5y_bumped = bumped.get_discount_factor(5.0)
        
        assert df_5y_bumped < df_5y
        
        fwd = curve.get_forward_rate(1.0, 5.0)
        assert 0.04 < fwd < 0.06

    def test_day_count_integration(self):
        """Test that day count convention is used correctly."""
        curve_act365 = YieldCurve(
            as_of_date=date(2024, 1, 15),
            pillars=[1.0, 2.0],
            zero_rates=[0.05, 0.05],
            day_count_convention="ACT/365"
        )
        
        target = date(2025, 1, 15)
        df = curve_act365.get_discount_factor(target)
        
        expected = np.exp(-0.05 * 1.0)
        assert df == pytest.approx(expected, abs=0.001)