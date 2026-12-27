# Decision Drivers — Demand Forecasting Capability

**Scenario:** Northvale Distribution (fictitious illustrative entity).
**Decision:** Build, Buy, or Boost a demand-forecasting capability.
**Date recorded:** 2026-Q2 (illustrative).

---

## Driver rubric

Eight drivers structure the decision. Each is scored 0-10 per option (10 = best outcome for the business), then multiplied by its weight. Weights reflect this firm's strategic context: financial impact and accuracy carry most weight; vendor lock-in and data governance carry less because neither is an immediate crisis, but both are tracked as fitness functions.

| # | Driver | Weight | Rationale for weight |
|---|--------|-------:|----------------------|
| 1 | Forecast accuracy uplift | 20% | Primary mechanism through which all financial benefits flow (working capital, service level). The highest-weight driver because it is the root cause of the capability gap. |
| 2 | Working capital release | 15% | Excess safety stock is a direct balance-sheet cost at this firm's scale. Each percentage point of MAPE improvement frees locked capital. |
| 3 | Service level improvement | 15% | Lost sales from out-of-stock events are the second-largest financial exposure. Distributor contracts typically carry service-level penalty clauses. |
| 4 | 3-yr total cost of ownership | 20% | Evaluated over 3 years because that is the decision horizon; beyond 3 years the Build option's accuracy advantage grows but the talent and infrastructure risks compound. |
| 5 | Time to value | 10% | Working capital and service-level benefits do not accrue until the system is live. An 18-month delay on Build has direct NPV consequences already captured in the financial model; this driver captures the strategic cost of that delay. |
| 6 | Talent risk | 8% | UK demand-planning and ML engineering talent is scarce. A 4-5 person specialist team is an operational dependency and an attrition risk. |
| 7 | Vendor lock-in | 7% | Relevant but not urgent. SaaS contracts for demand planning typically run 3-5 years with data-portability restrictions; the risk is managed, not ignored. |
| 8 | Data governance fit | 5% | UK GDPR and supply-chain data-sharing obligations apply. The Boost option retains proprietary SKU and promo data inside the business; the Buy option requires a data-processing agreement with the vendor. |

**Total weight: 100%.**

---

## Scores

Scores are based on the quantitative outputs of the financial model (`model/decision_model.py`) where the driver is directly measurable, and on structured judgement for the qualitative drivers. Each score is documented with a brief rationale below.

### Driver 1: Forecast accuracy uplift

| Option | Score | Basis |
|--------|------:|-------|
| Build | 10 | Achieves ~12% MAPE through full custom feature engineering on proprietary SKU, promo, seasonality, and promotional-uplift data. No vendor constraint on data schema or model architecture. |
| Boost | 9 | SaaS base model (~20% MAPE) augmented with a proprietary feature layer targeting promo and seasonal patterns, reaching ~15% MAPE. Close to Build, materially ahead of Buy. |
| Buy | 7 | Top-tier SaaS vendor on a generic demand signal. Limited access to proprietary promo data and no custom model architecture. Representative range: 18-22% MAPE in comparable deployments. |

### Driver 2: Working capital release

| Option | Score | Basis |
|--------|------:|-------|
| Build | 9 | ~23pp MAPE reduction releases an estimated £5.2m of safety stock (from a £15m base). |
| Boost | 8 | ~22pp MAPE reduction releases ~£4.5m. |
| Buy | 6 | ~17pp MAPE reduction releases ~£3.4m. |

Calculated via the safety-stock reduction chain in `model/decision_model.py`. See `docs/methodology.md §2`.

### Driver 3: Service level improvement

| Option | Score | Basis |
|--------|------:|-------|
| Build | 9 | Projected 8pp improvement (87% to 95%). |
| Boost | 8 | Projected 7pp improvement (87% to 94%). |
| Buy | 7 | Projected 5pp improvement (87% to 92%). |

Service level improvements translate to lost-sales recovery modelled at 30% gross margin contribution.

### Driver 4: 3-yr total cost of ownership

| Option | Score | Basis |
|--------|------:|-------|
| Buy | 9 | £0.26m Year 1, £0.18m per annum thereafter. 3-yr total ~£0.62m. Lowest TCO. |
| Boost | 6 | £0.34m Year 1, £0.25m per annum thereafter. 3-yr total ~£0.84m. |
| Build | 2 | £0.87m Year 1, £0.62m per annum thereafter. 3-yr total ~£2.1m. Scored low because high TCO is a cost, not a benefit. |

Scored 10 = lowest cost, 1 = highest cost.

### Driver 5: Time to value

| Option | Score | Basis |
|--------|------:|-------|
| Buy | 9 | 3-9 months (midpoint 6). Fastest deployment path. |
| Boost | 7 | 7-12 months (midpoint 9). Vendor onboarding plus feature-layer build sprint. |
| Build | 3 | 12-24 months (midpoint 18). No financial benefit accrues in Year 1 under the base scenario. |

### Driver 6: Talent risk

| Option | Score | Basis |
|--------|------:|-------|
| Buy | 9 | Requires one integration lead. No ML hiring dependency. |
| Boost | 7 | Requires one part-time DS post-deployment for feature-layer maintenance. Low dependency. |
| Build | 3 | Requires 4-5 specialist hires (3 DS, 1 ML engineer, 1 DE) in a tight UK market. The programme stalls if hiring takes 9+ months or if key hires leave. |

### Driver 7: Vendor lock-in

| Option | Score | Basis |
|--------|------:|-------|
| Build | 9 | Full control of model architecture, data pipelines, and product roadmap. No third-party dependency. |
| Boost | 5 | Vendor dependency on the SaaS base, partially hedged by the proprietary feature layer, which can be ported to an alternative vendor if needed. |
| Buy | 3 | Hard SaaS dependency. Data portability constraints and switching costs are high if the vendor changes pricing, roadmap, or exits the market. |

### Driver 8: Data governance fit

| Option | Score | Basis |
|--------|------:|-------|
| Build | 9 | All data stays inside the business. No third-party data-processing exposure. Full UK GDPR compliance by design. |
| Boost | 8 | Proprietary SKU/promo data retained inside the business. Only the base demand signal is shared with the vendor. Requires a standard data-processing agreement. |
| Buy | 6 | Data must be shared with the vendor for model training and inference. Requires a data-processing agreement; cross-border data transfer must be verified against the vendor's hosting location. |

---

## Weighted totals

| Driver | Weight | Build | Buy | Boost |
|--------|-------:|------:|----:|------:|
| Forecast accuracy uplift | 20% | 2.00 | 1.40 | 1.80 |
| Working capital release | 15% | 1.35 | 0.90 | 1.20 |
| Service level improvement | 15% | 1.35 | 1.05 | 1.20 |
| 3-yr total cost of ownership | 20% | 0.40 | 1.80 | 1.20 |
| Time to value | 10% | 0.30 | 0.90 | 0.70 |
| Talent risk | 8% | 0.24 | 0.72 | 0.56 |
| Vendor lock-in | 7% | 0.63 | 0.21 | 0.35 |
| Data governance fit | 5% | 0.45 | 0.30 | 0.40 |
| **Total** | **100%** | **6.72** | **7.28** | **7.41** |

Boost leads on the weighted rubric. Buy is close but loses ground on accuracy uplift and working capital, the two highest-weight drivers. Build has the strongest accuracy outcome but loses on TCO and speed.

---

## Weight sensitivity

The Boost conclusion holds under moderate weight shifts. Boost would lose to Buy only if the combined weight of TCO + time-to-value + talent risk exceeded ~50%, i.e. if speed and cost completely dominated the decision and accuracy was treated as largely equivalent across options. That is not a realistic framing for a firm whose primary problem is forecast accuracy, not cost reduction.

The weights are recorded here for transparency. They are an explicit input to the decision, not a mechanical output of it.
