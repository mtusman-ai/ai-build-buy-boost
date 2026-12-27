# ADR-001: Demand Forecasting Capability — Build, Buy, or Boost

**ID:** ADR-001
**Status:** Accepted (illustrative — see scenario note below)
**Date:** 2026-Q2 (illustrative)
**Deciders:** CFO, CIO/CDO, Chief Supply Chain Officer, Head of Commercial (illustrative roles)
**Template:** Nygard/Fundamentals-of-EA ADR format; informed by UK GDS ADR guidance

> **Scenario note.** Northvale Distribution is a FICTITIOUS entity created as an
> illustrative worked example. This ADR is not a real client record. All figures and
> assumptions are documented in `model/scenarios.yaml` and `data/assumptions.csv`.

---

## Context

Northvale Distribution is a mid-size UK FMCG distributor with approximately £180m in
annual revenue and ~12,000 active SKUs across ambient, chilled, and ambient-to-chill
product categories. Demand planning is currently managed in Microsoft Excel, with
forecasts built from 13-week rolling averages and manual promotional adjustments.

Two symptoms signal that the current approach has reached its limit:

1. **Excess safety stock.** Inventory cover is running ~35 days against a target of 22 days.
   The gap locks approximately £15m of working capital in stock that would otherwise be
   available for investment, debt reduction, or operational flexibility.

2. **Missed service levels.** Case-fill rates average 87% against a contracted target of 92%.
   The gap costs an estimated 2.5% of revenue in lost sales and, in some customer
   contracts, triggers penalty deductions.

The root cause is forecast accuracy. Current MAPE is approximately 37% at SKU-week level.
Reducing MAPE materially improves both symptoms: tighter forecasts reduce the safety stock
required to buffer demand uncertainty, and they reduce the stockouts that drive service-level
failures.

Northvale runs SAP ECC as its core ERP, with an S/4HANA migration in the five-year capital
plan; SAP IBP is therefore a natural Buy candidate, and ERP-migration timing is a live
constraint on any path. The question before the board is not *whether* to invest in better
forecasting, but *how*.
Three architecturally distinct paths are available: build an in-house ML capability,
purchase a SaaS demand-planning platform, or boost an existing SaaS platform with a
proprietary feature layer. This ADR records the decision and the reasoning behind it.

---

## Decision drivers

The full weighted rubric is in `decision-record/decision-drivers.md`. The eight drivers,
with their assigned weights, are:

| Priority | Driver | Weight |
|----------|--------|-------:|
| Equal | Forecast accuracy uplift | 20% |
| Equal | 3-yr total cost of ownership | 20% |
| Joint 3rd | Working capital release | 15% |
| Joint 3rd | Service level improvement | 15% |
| 5th | Time to value | 10% |
| 6th | Talent risk | 8% |
| 7th | Vendor lock-in | 7% |
| 8th | Data governance fit | 5% |

---

## Options considered

### Option 1: Build

**What this means.** Recruit a team of 3-5 data scientists, ML engineers, and data
engineers. Build a demand-forecasting ML platform from scratch: data pipelines, feature
engineering, model training and evaluation, serving layer, and monitoring.

**Advantages:**
- Highest forecast accuracy ceiling (~12% MAPE). Full custom feature engineering on
  proprietary promotional, seasonal, and route-to-market data.
- Full data sovereignty. No third-party data-processing exposure.
- No vendor lock-in. Full control of the model architecture and product roadmap.

**Disadvantages:**
- Highest 3-yr TCO (~£2.1m), driven by specialist headcount.
- Slowest time to value. System is not production-ready for 12-24 months.
- No financial benefit in Year 1. NPV is significantly depressed relative to the other options.
- Talent risk is material. Four to five specialist hires in a tight UK market; the programme
  stalls if hiring takes longer than planned or key individuals leave.

**3-yr NPV (base scenario):** ~£244k.

### Option 2: Buy

**What this means.** Contract with a SaaS demand-planning vendor (e.g. Anaplan, Blue
Yonder, o9 Solutions, or equivalent). Use the vendor's out-of-the-box demand model,
data connectors, and planning workflows.

**Advantages:**
- Lowest TCO (~£0.62m over 3 years).
- Fastest time to value (3-9 months to go-live).
- Minimal talent dependency. One integration lead handles the deployment.

**Disadvantages:**
- Accuracy limited by the vendor's generic demand signal. No proprietary promo or
  seasonal enrichment. Representative achieved MAPE: ~20%.
- Hard SaaS dependency. Contract lock-in; switching costs are high after data is
  embedded in vendor schemas.
- Leaves the largest working-capital upside on the table.

**3-yr NPV (base scenario):** ~£1,101k.

### Option 3: Boost (recommended)

**What this means.** Deploy a SaaS demand-planning vendor as the base model, then build a
proprietary feature layer on top: promo-uplift models, seasonal correction signals, and
SKU-level demand-decomposition that the vendor cannot access or replicate from their
standard data feeds. The feature layer is owned and hosted by Northvale.

**Advantages:**
- Materially better accuracy than Buy alone (~15% MAPE) at a fraction of the Build cost.
- Faster to value than Build (9 months vs 18+ months). Working-capital and service-level
  benefits begin accruing in Year 1.
- Partial vendor lock-in mitigation: the proprietary feature layer can be ported to an
  alternative vendor base if the SaaS relationship changes.
- Retains proprietary data inside the business. Only the base demand signal is shared
  with the vendor.
- Lower talent risk than Build: one part-time DS maintains the feature layer
  post-deployment, rather than a team of four to five.

**Disadvantages:**
- Higher TCO than Buy (~£0.84m vs ~£0.62m over 3 years).
- Architecture is more complex than Buy: two components to maintain (vendor platform
  and proprietary layer). Requires clear interface contracts between them.
- Vendor dependency remains. A vendor exit or pricing change still forces a migration,
  even if the feature layer can be ported.

**3-yr NPV (base scenario):** ~£1,245k.

---

## Decision

**Boost: deploy a SaaS demand-planning platform augmented with a proprietary promo
and seasonality feature layer.**

Boost achieves the best combination of forecast accuracy and financial return while
limiting the talent risk and time-to-value penalty that make Build unattractive on a
3-year horizon. It beats Buy on NPV by ~£144k in the base scenario, and on 88% of
Monte Carlo draws over the range of plausible assumptions, because the accuracy
advantage compounds into both working-capital release and lost-sales recovery.

---

## Consequences

**Positive:**
- Working capital release of approximately £4.5m (from the £15m safety stock base).
- Service level improvement from 87% to approximately 94% over 12 months post-deployment.
- 3-yr NPV of approximately £1.24m in the base scenario (median £1.37m across Monte Carlo draws).
- A proprietary analytical asset (the feature layer) that grows in value as more
  promotional and seasonal data accumulates.

**Negative / risks to manage:**
- Vendor dependency requires active contract management: data portability, exit clauses,
  and SLA enforcement.
- The feature layer introduces an ongoing maintenance commitment (~0.5 FTE DS per annum).
  If this resource is not protected in the budgeting cycle, feature quality degrades.
- Accuracy advantage over Buy depends on the quality of the proprietary promo and
  seasonality data. Poor data quality reduces the feature layer's signal value.

**Architectural fitness functions to monitor:**
- Forecast MAPE at SKU-week level, measured monthly. Target: below 17% within 6 months
  of go-live; below 15% within 12 months. A reading above 20% at month 12 triggers a
  decision review (see Falsifier below).
- Safety stock days-of-cover, measured monthly. Target: 22-26 days within 12 months.
- Case-fill rate, measured weekly. Target: above 92% within 9 months of go-live.

---

## Falsifier

The Boost decision would be proved wrong if, 18 months post-deployment, MAPE exceeds 22%
at SKU-week level with the feature layer active. That outcome would indicate either (a)
the vendor's base model has regressed, (b) the proprietary feature layer is not
contributing signal, or (c) the underlying data quality is insufficient for the model.
In that case the decision reverts to a re-evaluation: retaining Buy without the feature
layer, or commissioning a Build programme with a revised talent plan.

The falsifier is explicit and measurable. It is not a vague aspiration.

---

## Related artefacts

- `decision-record/decision-drivers.md` — full weighted rubric with per-driver scores
- `model/decision_model.py` — 3-yr financial model (TCO, NPV, working-capital chain)
- `model/scenarios.yaml` — all assumptions (edit to test your own scenario)
- `model/monte_carlo.py` — sensitivity analysis over uncertain inputs
- `docs/methodology.md` — methodology notes and source references
- `outputs/executive-one-pager.md` — C-suite summary
