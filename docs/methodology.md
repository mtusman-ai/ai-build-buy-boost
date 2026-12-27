# Methodology Notes

**Scenario:** Northvale Distribution (fictitious illustrative entity).
All model code is in `model/`. All assumptions are in `model/scenarios.yaml`.

---

## §1 — Revenue at risk and service-level uplift

**Revenue at risk** is the proportion of annual revenue lost to out-of-stock (OOS) events
at the current service level. Set at 2.5% of £180m revenue = £4.5m/year.

Source anchor: published supply-chain research places distributor OOS lost-sales
exposure in the 1.5-4.5% range for ambient FMCG categories; the base case uses 2.5%.
The Monte Carlo samples uniformly over 1.5-4.0%.

**Service-level uplift to revenue.** The current service level is 87%. The theoretical
ceiling is 100%, giving a maximum improvable gap of 13 percentage points (pp). For each
option, the fraction of that gap closed (e.g. 7pp out of 13pp for Boost) is applied to
the revenue at risk to estimate recoverable lost-sales revenue. That revenue is then
multiplied by the gross contribution margin (30%) to give the incremental margin benefit.

The approach is conservative in two respects. First, it assumes only the proportional
share of OOS events is recoverable — it does not claim that every pp of service-level
improvement converts directly to revenue at scale. Second, it uses a contribution margin
floor of 30%, which is low for ambient FMCG; using a higher margin would widen the
Boost advantage further.

---

## §2 — Safety stock reduction and working capital release

**Safety stock estimation.** Safety stock is estimated at £15m, derived from
approximately 30 days of COGS cover at a 70% cost-to-revenue ratio on £180m revenue.
The £15m is a blended estimate across the SKU portfolio; individual SKU safety stocks vary
with lead time, variability, and service-level targets.

**MAPE to safety stock reduction.** The standard safety-stock formula is:

```
SS = z × σ_demand × √(LT)
```

where z is the safety factor for the target service level, σ_demand is the standard
deviation of demand over the review period, and LT is lead time. For a normally
distributed demand signal, a 10pp improvement in MAPE reduces the effective σ_demand
by approximately 10-20%, which reduces safety stock by a similar proportion (other
factors held equal).

The model uses a simplified coefficient: each 1pp of MAPE improvement reduces required
safety stock by 1.5%. This implies a 20pp improvement (e.g. Boost, from 37% to 15%
MAPE) releases 30% of the £15m safety stock base = £4.5m.

The coefficient is deliberately conservative. Published supply-chain studies report
coefficients of 1.5-2.0 per cent per pp of MAPE improvement in comparable FMCG
environments; the model uses the lower bound.

**Working-capital cost saving.** Released safety stock frees capital that was
previously locked. The annual cost saving equals the released capital multiplied by the
WACC (8% in the base case), representing the opportunity cost of the freed capital.

The £4.5m release for Boost yields an annual saving of £4.5m × 8% = £360k.

---

## §3 — 3-year cash flows and NPV

**Structure.** Cash flows are modelled over four periods: t=0 (year_0, upfront
implementation cost) through t=3 (year_3). Annual costs repeat at the rates set in
`scenarios.yaml`. The discount rate is 12%, representing a mid-market UK FMCG hurdle
rate for a capital allocation of this size.

**Time to value.** Each option has a time-to-value (TTV) parameter, in months, after
which the system is live and benefits begin accruing. Year-1 benefit is pro-rated:

```
year_1_benefit = annual_benefit × max(0, (12 - TTV) / 12)
```

Build (TTV = 18 months) accrues no benefit in Year 1. Buy (TTV = 6 months) accrues
50% of the annual benefit. Boost (TTV = 9 months) accrues 25%.

**NPV formula:**

```
NPV = Σ (net_cash_flow_t / (1 + r)^t)  for t in {0, 1, 2, 3}
```

Net cash flow at each period = annual benefit (if live) minus annual running cost.

---

## §4 — Monte Carlo sensitivity

Ten thousand draws. Six uncertain parameters, each sampled from a uniform distribution
over a plausible range:

| Parameter | Low | High |
|-----------|-----|------|
| Baseline MAPE | 30% | 45% |
| Safety stock value | £12m | £18m |
| Buy annual cost | £150k | £220k |
| Boost annual cost | £210k | £320k |
| Discount rate | 8% | 15% |
| Revenue at risk | 1.5% | 4.0% |

All other parameters stay at base values. The seed is fixed (42) for reproducibility.
The tornado chart varies one parameter at a time (OAT) at ±20% of the base value.

---

## §5 — What the model does not capture

The model is a structured approximation, not a forecast. It excludes:

- Category-level heterogeneity. The 12,000-SKU portfolio has very different demand
  patterns, margin profiles, and lead times across categories. The model uses blended
  averages throughout.
- Promotional-uplift complexity. The Boost option's accuracy gain depends heavily on the
  quality and completeness of promotional data. Poor promotional data coverage reduces
  the feature layer's contribution.
- Vendor-specific accuracy benchmarks. The Buy MAPE assumption (20%) is drawn from
  published ranges for mid-market FMCG SaaS; the actual performance depends on the
  specific vendor and the quality of the integration.
- Organisational change. Build and Boost both require behaviour change from commercial
  and supply-chain teams. Adoption risk is real but not modelled.
- Post-year-3 value. The model stops at 3 years. Build's accuracy advantage would grow
  over a longer horizon as the team accumulates proprietary training data; this favours
  Build more than the 3-year NPV suggests.

These omissions are documented so that a reader using this template with real data can
identify which inputs are most likely to shift the outcome in their context.
