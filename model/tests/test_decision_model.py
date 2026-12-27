"""
Tests for model/decision_model.py.

Run with:
    pytest
or via the Makefile:
    make test
"""

from __future__ import annotations

import pytest

from model.decision_model import (
    build_cash_flows,
    build_driver_scores,
    compute_annual_benefit,
    compute_mape_improvement,
    compute_npvs,
    compute_working_capital_release,
    load_scenarios,
    npv,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def scenarios() -> dict:
    return load_scenarios()


@pytest.fixture(scope="module")
def cash_flows(scenarios) -> dict:
    return build_cash_flows(scenarios)


@pytest.fixture(scope="module")
def npvs(scenarios, cash_flows) -> dict:
    return compute_npvs(cash_flows, scenarios["model"]["discount_rate"])


# ---------------------------------------------------------------------------
# Scenario loading
# ---------------------------------------------------------------------------

class TestLoadScenarios:
    def test_loads_without_error(self, scenarios):
        assert isinstance(scenarios, dict)

    def test_required_top_level_keys(self, scenarios):
        for key in ("northvale", "options", "model", "decision_drivers"):
            assert key in scenarios, f"Missing top-level key: {key}"

    def test_all_three_options_in_costs(self, scenarios):
        costs = scenarios["options"]["costs_gbp"]
        for option in ("build", "buy", "boost"):
            assert option in costs, f"Missing cost entry: {option}"
            assert "annual_gbp" in costs[option]

    def test_decision_drivers_non_empty(self, scenarios):
        assert len(scenarios["decision_drivers"]) >= 1

    def test_weights_sum_to_one(self, scenarios):
        total = sum(d["weight"] for d in scenarios["decision_drivers"])
        assert total == pytest.approx(1.0, abs=0.01)


# ---------------------------------------------------------------------------
# MAPE improvement
# ---------------------------------------------------------------------------

class TestMapeImprovement:
    def test_positive_improvement_when_achieved_below_baseline(self):
        result = compute_mape_improvement(
            37.0, {"build": 12.0, "buy": 20.0, "boost": 15.0}
        )
        assert result["build"] == pytest.approx(25.0)
        assert result["buy"] == pytest.approx(17.0)
        assert result["boost"] == pytest.approx(22.0)

    def test_zero_improvement_when_no_change(self):
        result = compute_mape_improvement(30.0, {"flat": 30.0})
        assert result["flat"] == pytest.approx(0.0)

    def test_all_options_returned(self):
        inputs = {"a": 10.0, "b": 20.0}
        result = compute_mape_improvement(30.0, inputs)
        assert set(result.keys()) == {"a", "b"}


# ---------------------------------------------------------------------------
# Working capital release
# ---------------------------------------------------------------------------

class TestWorkingCapitalRelease:
    def test_higher_mape_improvement_gives_more_release(self):
        improvements = {"high": 25.0, "low": 10.0}
        releases = compute_working_capital_release(15_000_000, improvements, 1.5)
        assert releases["high"] > releases["low"]

    def test_zero_improvement_gives_zero_release(self):
        releases = compute_working_capital_release(15_000_000, {"flat": 0.0}, 1.5)
        assert releases["flat"] == pytest.approx(0.0)

    def test_known_value(self):
        # 20pp * 1.5 per cent per pp = 30% reduction on £10m = £3m
        releases = compute_working_capital_release(10_000_000, {"x": 20.0}, 1.5)
        assert releases["x"] == pytest.approx(3_000_000)


# ---------------------------------------------------------------------------
# Annual benefit
# ---------------------------------------------------------------------------

class TestAnnualBenefit:
    def test_returns_all_options(self):
        wc = {"build": 500_000, "buy": 300_000}
        sl = {"build": 8.0, "buy": 5.0}
        result = compute_annual_benefit(wc, 0.08, 4_500_000, sl, 0.30)
        assert set(result.keys()) == {"build", "buy"}

    def test_higher_wc_and_sl_gives_higher_benefit(self):
        wc = {"good": 1_000_000, "poor": 100_000}
        sl = {"good": 10.0, "poor": 2.0}
        result = compute_annual_benefit(wc, 0.08, 4_500_000, sl, 0.30)
        assert result["good"] > result["poor"]


# ---------------------------------------------------------------------------
# NPV
# ---------------------------------------------------------------------------

class TestNPV:
    def test_positive_net_flows_produce_positive_npv(self):
        cf = {"y0": 0.0, "y1": 100.0, "y2": 100.0, "y3": 100.0}
        assert npv(cf, 0.10) > 0

    def test_large_upfront_cost_reduces_npv(self):
        cf_no_cost = {"y0": 0.0, "y1": 100.0, "y2": 100.0, "y3": 100.0}
        cf_with_cost = {"y0": -500.0, "y1": 100.0, "y2": 100.0, "y3": 100.0}
        assert npv(cf_with_cost, 0.10) < npv(cf_no_cost, 0.10)

    def test_higher_discount_rate_reduces_npv(self):
        cf = {"y0": -100.0, "y1": 80.0, "y2": 80.0, "y3": 80.0}
        assert npv(cf, 0.05) > npv(cf, 0.15)

    def test_zero_flows_give_zero_npv(self):
        cf = {"y0": 0.0, "y1": 0.0, "y2": 0.0, "y3": 0.0}
        assert npv(cf, 0.12) == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# Cash-flow construction
# ---------------------------------------------------------------------------

class TestBuildCashFlows:
    def test_all_three_options_present(self, cash_flows):
        assert set(cash_flows.keys()) == {"build", "buy", "boost"}

    def test_all_four_years_present(self, cash_flows):
        for option, cf in cash_flows.items():
            for year in ("year_0", "year_1", "year_2", "year_3"):
                assert year in cf, f"Missing {year} for {option}"

    def test_build_year_0_is_negative_or_zero(self, cash_flows):
        assert cash_flows["build"]["year_0"] <= 0

    def test_build_year_1_has_no_benefit(self, scenarios, cash_flows):
        # Build time-to-value >= 12 months, so year-1 fraction = 0
        ttv = scenarios["options"]["time_to_value_months"]["build"]
        if ttv >= 12:
            annual_cost = scenarios["options"]["costs_gbp"]["build"]["annual_gbp"]
            assert cash_flows["build"]["year_1"] == pytest.approx(-annual_cost)

    def test_year_2_and_3_equal_for_each_option(self, cash_flows):
        for option, cf in cash_flows.items():
            assert cf["year_2"] == pytest.approx(cf["year_3"], rel=1e-9)

    def test_year_2_greater_than_year_1_for_buy(self, cash_flows):
        # Buy comes online partway through Year 1; full benefit in Year 2
        assert cash_flows["buy"]["year_2"] > cash_flows["buy"]["year_1"]


# ---------------------------------------------------------------------------
# NPV comparison
# ---------------------------------------------------------------------------

class TestComputeNPVs:
    def test_all_options_returned(self, npvs):
        assert set(npvs.keys()) == {"build", "buy", "boost"}

    def test_boost_higher_npv_than_build(self, npvs):
        """Base scenario should show Boost > Build on NPV."""
        assert npvs["boost"] > npvs["build"]

    def test_buy_higher_npv_than_build(self, npvs):
        """Both SaaS options should outperform Build on a 3-yr NPV horizon."""
        assert npvs["buy"] > npvs["build"]

    def test_all_npvs_are_finite(self, npvs):
        import math
        for option, val in npvs.items():
            assert math.isfinite(val), f"Non-finite NPV for {option}: {val}"


# ---------------------------------------------------------------------------
# Driver scores
# ---------------------------------------------------------------------------

class TestDriverScores:
    def test_weights_sum_to_one(self, scenarios):
        df = build_driver_scores(scenarios)
        assert df["weight"].sum() == pytest.approx(1.0, abs=0.01)

    def test_scores_within_0_to_10(self, scenarios):
        df = build_driver_scores(scenarios)
        for col in ("build_score", "buy_score", "boost_score"):
            assert (df[col] >= 0).all()
            assert (df[col] <= 10).all()

    def test_weighted_scores_within_range(self, scenarios):
        df = build_driver_scores(scenarios)
        for col in ("build_weighted", "buy_weighted", "boost_weighted"):
            assert (df[col] >= 0).all()
            assert (df[col] <= 10).all()

    def test_boost_highest_weighted_total(self, scenarios):
        df = build_driver_scores(scenarios)
        totals = {
            "build": df["build_weighted"].sum(),
            "buy": df["buy_weighted"].sum(),
            "boost": df["boost_weighted"].sum(),
        }
        assert totals["boost"] == max(totals.values())
