# ai-build-buy-boost

> **Recommendation: Boost.** A mid-size UK FMCG distributor with £180m revenue,
> ~12,000 SKUs, and 37% forecast MAPE should deploy a SaaS demand-planning platform
> and augment it with a proprietary promo and seasonality feature layer.
> 3-yr NPV: ~£1.24m. Boost beats Buy on NPV in 88% of Monte Carlo draws.
> The decision algorithm is in `model/decision_model.py`. Edit `model/scenarios.yaml`
> to test your own numbers.

**Northvale Distribution is a FICTITIOUS illustrative entity.** All figures are
synthetic, seeded from published supply-chain and SaaS benchmarks. No real client,
engagement, or proprietary data is involved.

---

## Why a decision repo, not a model repo

Four repositories on this profile cover predictive modelling:
a RAG-enabled NLP service, a time-series forecasting pipeline, and two clinical ML
classifiers. The modelling question is largely settled.

The question most organisations actually struggle with is upstream. The hard
question is not whether to build a forecast model. It is which architecture
makes sense. Build in-house, buy a vendor platform, or augment a vendor
platform with proprietary features. And if Boost is right, which signals
belong in the proprietary layer?

That question requires a different toolkit. The repo uses Architecture Decision
Records, architecture fitness functions, a financial model tracing forecast
accuracy to working capital and service level, and an explicit falsifier that
would prove the decision wrong.

This repository applies that toolkit to one realistic board-level question:
*Build, Buy, or Boost demand-forecasting at a mid-size UK FMCG distributor?*

The forecasting algorithm is deliberately a black box. It is labelled, not built.

---

## The scenario

**Company:** Northvale Distribution (fictitious). Mid-size UK FMCG distributor.
~£180m annual revenue. ~12,000 SKUs. Spreadsheet-driven demand planning.

**Problem 1 — Excess safety stock.** Inventory cover is running ~35 days against a
22-day target. The gap locks an estimated £15m of working capital in stock that a
better forecast would not require.

**Problem 2 — Missed service levels.** Case-fill averages 87% against a 92% contracted
target. The gap costs approximately 2.5% of revenue in lost sales.

**Root cause:** forecast MAPE of ~37% at SKU-week level.

**Existing stack (a real decision is never greenfield).** Northvale runs SAP ECC, with
an S/4HANA migration in its five-year capital plan. SAP IBP is therefore a natural Buy
candidate, but it carries a migration-timing dependency, and any SaaS vendor's SAP
connectors and the ERP upgrade cycle weigh on the Time-to-Value driver. The evaluation
treats the incumbent-ERP path as one of the shortlisted options, not a blank slate.

**Question for the board:** Build an in-house ML capability, purchase a SaaS
demand-planning platform, or Boost a SaaS platform with proprietary features?

---

## Three options

| | Build | Buy | Boost |
|---|---|---|---|
| Description | Recruit 4-5 ML/DS/DE specialists; build a bespoke forecasting platform | Deploy a SaaS demand-planning vendor out of the box | Deploy SaaS as the base model; build a proprietary promo and seasonality feature layer on top |
| Achieved MAPE | ~12% | ~20% | ~15% |
| Time to live | 12-24 months | 3-9 months | 7-12 months |
| 3-yr TCO | ~£2.1m | ~£0.6m | ~£0.8m |
| Key risk | Talent; 18+ months with no benefit | Vendor lock-in; accuracy ceiling | Feature-layer maintenance; dual-component architecture |

---

## Decision drivers and weights

Eight drivers structure the decision. They are scored 0-10 per option and multiplied
by their weights. The full rubric, with per-driver rationale, is in
`decision-record/decision-drivers.md`.

| Driver | Weight | Why this weight |
|--------|-------:|-----------------|
| Forecast accuracy uplift | 20% | Root driver of both financial outcomes. |
| 3-yr total cost of ownership | 20% | Evaluated over 3 years; the horizon where Build's accuracy advantage and its cost disadvantage are both visible. |
| Working capital release | 15% | Each point of MAPE improvement reduces required safety stock. |
| Service level improvement | 15% | Lost-sales recovery and penalty-clause avoidance. |
| Time to value | 10% | Benefits do not accrue until the system is live. |
| Talent risk | 8% | UK ML engineering talent is scarce; a 4-5 person team is a programme dependency. |
| Vendor lock-in | 7% | Relevant but manageable; contractual data-portability terms mitigate it. |
| Data governance fit | 5% | UK GDPR and supply-chain data-sharing obligations apply. |

---

## Results

### Trade-off matrix (weighted driver scores)

| Driver | Build | Buy | Boost |
|--------|------:|----:|------:|
| Forecast accuracy uplift | 2.00 | 1.40 | **1.80** |
| Working capital release | 1.35 | 0.90 | **1.20** |
| Service level improvement | 1.35 | 1.05 | **1.20** |
| 3-yr TCO | 0.40 | **1.80** | 1.20 |
| Time to value | 0.30 | **0.90** | 0.70 |
| Talent risk | 0.24 | **0.72** | 0.56 |
| Vendor lock-in | **0.63** | 0.21 | 0.35 |
| Data governance fit | **0.45** | 0.30 | 0.40 |
| **Total** | 6.72 | 7.28 | **7.41** |

### Risk-adjusted NPV (base scenario, 12% discount rate)

| Option | Year 0 | Year 1 | Year 2 | Year 3 | 3-yr NPV |
|--------|-------:|-------:|-------:|-------:|---------:|
| Build | -£200k | -£620k | +£625k | +£625k | ~£244k |
| Buy | -£80k | +£215k | +£609k | +£609k | ~£1,101k |
| Boost | -£100k | +£22k | +£837k | +£837k | ~£1,245k |

Boost achieves the highest NPV because the accuracy advantage over Buy compounds
into both working-capital release (£4.5m vs £3.4m) and service-level recovery
(7pp vs 5pp). That gap generates ~£300k more annual benefit at only ~£70k
higher annual cost.

### Monte Carlo sensitivity (10,000 draws)

Uncertain inputs sampled over published ranges: baseline MAPE 30-45%, safety stock
£12-18m, Buy cost £150-220k/yr, Boost cost £210-320k/yr, discount rate 8-15%, revenue
at risk 1.5-4.0%.

| Percentile | Build NPV | Buy NPV | Boost NPV |
|-----------|----------:|--------:|----------:|
| 10th | -£141k | £755k | £817k |
| 50th (median) | £398k | £1,226k | £1,373k |
| 90th | £932k | £1,691k | £1,922k |

**Boost beats both alternatives in 88% of draws.** The tail risk for Build is
significant: in the worst 10% of draws, Build produces a negative NPV.

---

## Recommendation, implications, and falsifier

**Decision: Boost.**

Deploy a SaaS demand-planning platform. Build a proprietary promo and seasonality
feature layer that augments the vendor's base model with signals the vendor cannot
access. Own and host the feature layer inside the business.

**Implications:**

- Working capital released: ~£4.5m. Annual cost saving: ~£360k.
- Service-level improvement: 87% to ~94% within 12 months of go-live.
- Proprietary asset created: a feature layer that grows in value as promotional data
  accumulates and is portable across vendor platforms.
- Vendor dependency managed: negotiate data-export and exit clauses at contract signing.
- One DS required for feature-layer maintenance (~0.5 FTE annually post-deployment).

**Falsifier.** The Boost decision would be proved wrong if MAPE exceeds 22% at SKU-week
level 18 months after go-live with the feature layer active. That outcome indicates
either vendor model regression, feature-layer failure, or data-quality problems.
Trigger: decision review with a revised Build or pure-Buy plan.

The falsifier is explicit and measurable. See `decision-record/ADR-001-demand-forecasting.md`
for the full Architecture Decision Record.

---

## How to reproduce

```bash
git clone https://github.com/mtusman-ai/ai-build-buy-boost
cd ai-build-buy-boost
pip install -r requirements.txt
make run
```

`make run` produces six output files in `outputs/`:

| File | Contents |
|------|---------|
| `npv_comparison.png` | Bar chart of 3-yr NPV per option |
| `driver_scores.png` | Weighted decision-driver scores |
| `cash_flows.csv` | Year-by-year net cash flow per option |
| `mc_npv_distributions.png` | Overlaid NPV histograms from Monte Carlo |
| `tornado.png` | OAT sensitivity: Boost NPV at ±20% parameter change |
| `mc_summary.csv` | Percentile summary across 10,000 draws |

To change the scenario, edit `model/scenarios.yaml` and re-run `make run`. Every
assumption is documented in that file and in `data/assumptions.csv`.

Run the tests:

```bash
make test
```

31 unit tests cover the financial model, the driver-score rubric, and the NPV
calculation. CI runs on every push via GitHub Actions.

---

## Frameworks used

**Architecture Decision Records (ADR).** Michael Nygard's ADR format, as documented in
*Fundamentals of Enterprise Architecture* (2024), structures the decision: context,
drivers, options with explicit pros and cons, decision, consequences, and a falsifier.
See `decision-record/ADR-001-demand-forecasting.md`.

**UK Government Digital Service (GDS) ADR guidance.** The GDS recommends recording the
status of each ADR (Proposed, Accepted, Deprecated, Superseded) and making the decision
log accessible to the team. This repo follows that convention.

**MIT Sloan Build-Buy-Partner framework.** The three-option framing is standard in the
capabilities literature. The Boost option (an augmented SaaS pattern) sits between Buy
and Build on the capability-control spectrum: it captures vendor speed and cost, while
retaining proprietary analytical assets.

**Architecture fitness functions.** From *Building Evolutionary Architectures* (Ford et
al., 2017). Fitness functions are measurable metrics that tell you when an architecture
decision is performing as intended. MAPE, days-of-cover, and case-fill rate are the
three fitness functions defined in ADR-001. They are not afterthoughts; they are part of
the decision.

**Data-product thinking.** The proprietary feature layer is treated as a data product.
It has an owner (the DS role), a service-level agreement (MAPE target), a consumer
(the SaaS vendor's demand model), and a contract (the vendor API specification).
Framing it this way makes the maintenance commitment explicit and governs the
interface boundary.

---

## About the author

M Usman. Enterprise and Data Architect, Applied-AI Researcher.

I work where enterprise data architecture meets applied AI, drawing on 18+ years
leading large-scale analytics programmes across MENA FMCG. That record includes
Oracle and SAP ERP rollouts (Fujitsu and IBM as system integrators), Master Data
Management and data-nomenclature standards, and end-to-end BI architecture on
Tableau and QlikView for an AED 3B+ business.
I have been on both sides of the Build/Buy/Boost question at operating-company
and group level, making and living with these decisions.

My doctoral research is in real-time scheduling for heterogeneous cloud. I hold an MSc Computing with Distinction from the University of Huddersfield.

I write *Signal to Decision*, a monthly newsletter on decision intelligence for AI
transformation.

*From enterprise data to production AI.*

GitHub: [github.com/mtusman-ai](https://github.com/mtusman-ai)
LinkedIn: [linkedin.com/in/tariqusman](https://www.linkedin.com/in/tariqusman/)
Contact: [mt_usman@outlook.com](mailto:mt_usman@outlook.com)

---

## Licence

MIT. See `LICENSE`.

