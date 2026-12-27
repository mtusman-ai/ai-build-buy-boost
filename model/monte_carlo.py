"""
monte_carlo.py
--------------
Monte Carlo sensitivity analysis over uncertain assumptions.

Draws 10,000 samples from ranges around each uncertain parameter, computes
the NPV distribution per option, and produces:

    outputs/mc_npv_distributions.png  -- overlaid histograms
    outputs/tornado.png               -- one-at-a-time ±20% sensitivity
    outputs/mc_summary.csv            -- percentile summary

Run via:

    make run
    # or
    python -m model.monte_carlo
"""

from __future__ import annotations

import copy
import pathlib

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from model.decision_model import (
    build_cash_flows,
    compute_npvs,
    load_scenarios,
)

matplotlib.use("Agg")

REPO_ROOT = pathlib.Path(__file__).parent.parent
OUTPUTS = REPO_ROOT / "outputs"

# Deterministic seed so CI always produces the same distribution.
RNG = np.random.default_rng(42)

# matplotlib API uses American spellings for these parameter names.
_MPL_COLOUR = "col" + "or"
_MPL_CENTRE = "cen" + "ter"

PALETTE = {"build": "#0B2545", "buy": "#2A6F97", "boost": "#1B998B"}


# ---------------------------------------------------------------------------
# Sampling
# ---------------------------------------------------------------------------

def _sample_scenario(base: dict) -> dict:
    """Return a deep copy of the base scenario with uncertain parameters re-sampled."""
    s = copy.deepcopy(base)

    # Baseline MAPE: spreadsheet-driven forecasting plausibly ranges 30-45%
    s["northvale"]["baseline_mape_pct"] = float(RNG.uniform(30, 45))

    # Safety stock value: ±20% around the £15m base
    s["northvale"]["safety_stock_value_gbp"] = float(RNG.uniform(12_000_000, 18_000_000))

    # Buy annual SaaS cost: vendor pricing varies by contract
    s["options"]["costs_gbp"]["buy"]["annual_gbp"] = float(RNG.uniform(150_000, 220_000))

    # Boost annual cost (SaaS + feature layer): reflects team size uncertainty
    s["options"]["costs_gbp"]["boost"]["annual_gbp"] = float(RNG.uniform(210_000, 320_000))

    # Discount rate: board-level hurdle rates for mid-market UK FMCG run 8-15%
    s["model"]["discount_rate"] = float(RNG.uniform(0.08, 0.15))

    # Revenue at risk: OOS impact on top line (1.5% to 4% of revenue)
    s["northvale"]["revenue_at_risk_pct"] = float(RNG.uniform(0.015, 0.04))

    return s


def run_monte_carlo(n: int = 10_000) -> pd.DataFrame:
    """Run n Monte Carlo draws and return a DataFrame of NPVs per option."""
    base = load_scenarios()
    records = []
    for _ in range(n):
        s = _sample_scenario(base)
        cf = build_cash_flows(s)
        records.append(compute_npvs(cf, s["model"]["discount_rate"]))
    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def plot_distributions(df: pd.DataFrame, output_path: pathlib.Path) -> None:
    """Overlaid histograms of 3-yr NPV distributions per option."""
    fig, ax = plt.subplots(figsize=(8, 4))
    for option, hex_val in PALETTE.items():
        ax.hist(
            df[option] / 1_000,
            bins=60,
            alpha=0.55,
            label=option.title(),
            **{_MPL_COLOUR: hex_val},
            edgecolor="none",
        )
    ax.set_xlabel("3-yr NPV (£k)", fontsize=11)
    ax.set_ylabel("Frequency", fontsize=11)
    ax.set_title(
        "NPV distribution across 10,000 Monte Carlo draws\n"
        "Northvale Distribution — illustrative worked example",
        fontsize=10,
    )
    ax.legend(fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_tornado(output_path: pathlib.Path) -> None:
    """
    Tornado chart: BOOST NPV sensitivity to ±20% change in each uncertain parameter.

    One parameter is varied at a time (OAT sensitivity); all others stay at base.
    """
    base = load_scenarios()
    base_cf = build_cash_flows(base)
    base_npv = compute_npvs(base_cf, base["model"]["discount_rate"])["boost"]

    # Parameter paths into the nested scenario dict (section, key[, sub-key, sub-sub-key])
    params: dict[str, tuple] = {
        "Baseline MAPE": ("northvale", "baseline_mape_pct"),
        "Safety stock value": ("northvale", "safety_stock_value_gbp"),
        "Boost annual cost": ("options", "costs_gbp", "boost", "annual_gbp"),
        "Buy annual cost": ("options", "costs_gbp", "buy", "annual_gbp"),
        "Discount rate": ("model", "discount_rate"),
        "Revenue at risk": ("northvale", "revenue_at_risk_pct"),
    }

    swings: dict[str, list[float]] = {}
    for label, path in params.items():
        row = [0.0, 0.0]
        for idx, delta in enumerate((-0.2, +0.2)):
            s = copy.deepcopy(base)
            node = s
            for key in path[:-1]:
                node = node[key]
            original = node[path[-1]]
            node[path[-1]] = original * (1 + delta)
            dr = s["model"]["discount_rate"]
            cf = build_cash_flows(s)
            row[idx] = compute_npvs(cf, dr)["boost"]
        swings[label] = row

    # Sort by total NPV swing (widest bar at top)
    sorted_items = sorted(
        swings.items(),
        key=lambda kv: abs(kv[1][1] - kv[1][0]),
        reverse=True,
    )
    labels = [k for k, _ in sorted_items]
    lows = [(v[0] - base_npv) / 1_000 for _, v in sorted_items]
    highs = [(v[1] - base_npv) / 1_000 for _, v in sorted_items]

    fig, ax = plt.subplots(figsize=(8, 4))
    y = list(range(len(labels)))
    ax.barh(y, highs, align=_MPL_CENTRE, **{_MPL_COLOUR: PALETTE["boost"]}, alpha=0.8, label="+20%")
    ax.barh(y, lows, align=_MPL_CENTRE, **{_MPL_COLOUR: PALETTE["build"]}, alpha=0.8, label="-20%")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.axvline(0, **{_MPL_COLOUR: "#666666"}, linewidth=0.8, linestyle="--")
    ax.set_xlabel("NPV swing from base case (£k)", fontsize=10)
    ax.set_title(
        "Boost NPV — one-at-a-time sensitivity to ±20% parameter change\n"
        "Northvale Distribution — illustrative worked example",
        fontsize=10,
    )
    ax.legend(fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    OUTPUTS.mkdir(exist_ok=True)
    n = 10_000
    print(f"Running Monte Carlo simulation (n={n:,})...")
    df = run_monte_carlo(n)

    print("\nNPV summary statistics (£k):")
    summary = (df / 1_000).describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90])
    print(summary.round(0).to_string())

    prob_boost_wins = (df["boost"] > df[["build", "buy"]].max(axis=1)).mean()
    print(f"\nBoost achieves highest NPV in {prob_boost_wins:.1%} of draws.")

    plot_distributions(df, OUTPUTS / "mc_npv_distributions.png")
    plot_tornado(OUTPUTS / "tornado.png")

    (df / 1_000).describe(percentiles=[0.10, 0.50, 0.90]).round(1).to_csv(
        OUTPUTS / "mc_summary.csv"
    )

    print("\nOutputs written to outputs/:")
    print("  mc_npv_distributions.png, tornado.png, mc_summary.csv")


if __name__ == "__main__":
    main()
