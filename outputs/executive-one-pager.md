# Executive Summary — Demand Forecasting Capability Decision

**Northvale Distribution | Decision: Build / Buy / Boost | Illustrative worked example**

---

## The problem

Spreadsheet-based demand planning has left two problems: a £15m safety-stock overhang, and
a case-fill rate of 87% against a 92% contracted target. Both trace to one root cause:
forecast MAPE of ~37% at SKU-week level. The business is losing an estimated £4.5m per
year in out-of-stock revenue and paying an implicit capital cost of ~£1.2m per year to
hold stock that a better forecast would not require.

The question is not whether to invest in better forecasting. The question is how.

---

## The options

| | Build | Buy | Boost |
|---|---|---|---|
| What | In-house ML team and platform | SaaS demand-planning vendor | SaaS vendor base + proprietary feature layer |
| Achieved MAPE | ~12% | ~20% | ~15% |
| Time to live | 12-24 months | 3-9 months | 7-12 months |
| 3-yr TCO | ~£2.1m | ~£0.6m | ~£0.8m |
| 3-yr NPV (base) | ~£244k | ~£1.1m | ~£1.2m |

---

## Recommendation: Boost

Deploy a SaaS demand-planning platform as the base model. Build a proprietary
promo and seasonality feature layer on top. Own and host that layer inside the business.

**Why not Build?** The in-house team approach reaches the highest accuracy ceiling but
takes 18+ months before a single benefit accrues. On a 3-year horizon, the TCO (~£2.1m)
consumes most of the financial return. The talent risk is also real: four to five
specialist hires in a tight market, with no fallback if hiring slips.

**Why not Buy alone?** Buy is the fastest and cheapest path. It falls short because the
generic vendor model cannot ingest the proprietary promotional and seasonal signals that
drive demand volatility in this portfolio. The accuracy gap (20% vs 15% MAPE) translates
to roughly £1.1m less working-capital release and ~2pp less service-level recovery
than Boost, compounded over three years.

**Why Boost?** Boost captures 87% of Build's accuracy benefit at 40% of Build's cost,
and is live seven to nine months sooner than Build. It beats Buy on both NPV (£1.24m vs
£1.10m in the base scenario) and on accuracy, because the proprietary feature layer adds
the signal that the vendor's generic model cannot see. The feature layer is a proprietary
analytical asset that grows in value as promotional data accumulates.

---

## Financial summary (base scenario)

| | Build | Buy | Boost |
|---|---|---|---|
| Working capital released | £5.2m | £3.4m | £4.5m |
| Annual WC cost saving | £0.41m | £0.27m | £0.36m |
| Annual revenue recovery (margin) | £0.83m | £0.52m | £0.73m |
| Annual benefit | £1.24m | £0.79m | £1.09m |
| 3-yr NPV | £0.24m | £1.10m | £1.24m |

Boost achieves the highest NPV in 88% of Monte Carlo draws over the range of plausible
assumptions (see `outputs/mc_summary.csv`).

---

## Risks and how they are managed

| Risk | Mitigation |
|------|-----------|
| Vendor lock-in | Proprietary feature layer is portable; include data-export and exit clauses in the SaaS contract from day one. |
| Feature layer quality | Tie go/no-go on the feature-layer build to a data-quality audit of the promotional and seasonal data sources before the SaaS contract is signed. |
| Ongoing maintenance | Ring-fence 0.5 FTE DS in the annual planning cycle specifically for feature-layer maintenance. Treat it as an infrastructure cost, not a project budget. |
| Accuracy shortfall | Measure MAPE monthly from go-live. If MAPE exceeds 22% at month 18, the decision is revisited (see ADR-001 falsifier). |

---

## Next steps

1. Issue RFP to three to four shortlisted SaaS demand-planning vendors. Evaluation
   criteria: API data access for the feature layer, promotional data handling, mid-market
   UK FMCG references, and data-portability contractual terms.
2. Commission a promotional-data quality audit from the analytics team. The Boost
   option's accuracy advantage depends on clean promo and event data.
3. Appoint one DS to own the feature-layer build. Start the feature-engineering backlog
   in parallel with the vendor selection.
4. Set the MAPE and service-level fitness functions in the supply-chain reporting
   dashboard before go-live, so measurement starts from a clean baseline.

---

*This document is a C-suite summary of the decision model in this repository. All
figures are from `model/scenarios.yaml` and `model/decision_model.py`. Run `make run`
to reproduce them. Northvale Distribution is a FICTITIOUS illustrative entity.*
