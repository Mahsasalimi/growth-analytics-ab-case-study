# Business case: what is a 10 percent conversion lift worth?

Script: `notebooks/04_business_case.py`. Output: `data/business_case_*.csv`, `docs/figures/business_case_tornado.png`.

**Illustrative model.** Users, conversion (1.64%) and revenue per buyer (81.96 USD) are real, from the GA4 sample. Margin, implementation cost, seasonality and decay are assumptions chosen for the exercise, not data. Change them in the script to fit a real company.

## Model
Extra yearly revenue = yearly users x conversion x relative lift x (1 - decay/2) x revenue per buyer. Revenue per buyer is held constant.
- Seasonality factor: the sample covers November to January with the holiday peak, so a typical quarter is assumed to be 80 percent of it (base).
- Decay: share of the effect that wears off during the year (novelty), applied as an average haircut.
- Baseline yearly revenue under the base assumptions: about 1.15 million USD.

## Three scenarios (year one)
| Scenario | Lift | Season | Decay | Margin | Cost (USD) | Extra revenue | Extra profit | Net year one | Payback |
|---|---|---|---|---|---|---|---|---|---|
| Conservative | 5% | 0.70 | 40% | 25% | 50,000 | 40,232 | 10,058 | -39,942 | about 60 months |
| Base | 10% | 0.80 | 20% | 30% | 40,000 | 103,453 | 31,036 | -8,964 | about 15 months |
| Optimistic | 15% | 0.90 | 10% | 35% | 40,000 | 184,276 | 64,497 | +24,497 | about 7 months |

## Sensitivity (base case, net year one -8,964 USD)
| Assumption varied | Range | Swing in net profit (USD) |
|---|---|---|
| Implementation cost | 80,000 to 20,000 | 60,000 |
| Lift | 5% to 15% | 31,036 |
| Margin | 20% to 40% | 20,691 |
| Seasonality | 0.6 to 1.0 | 15,518 |
| Traffic | -20% to +20% | 12,414 |
| Revenue per buyer | -20% to +20% | 12,414 |
| Decay | 0% to 50% | 8,621 |

Break-even lift under the base assumptions: **12.9 percent**.

Lift x margin, net year-one profit (USD):
| | Margin 20% | Margin 30% | Margin 40% |
|---|---|---|---|
| Lift 2% | -35,862 | -33,793 | -31,724 |
| Lift 5% | -29,655 | -24,482 | -19,309 |
| Lift 10% | -19,309 | -8,964 | +1,381 |
| Lift 15% | -8,964 | +6,554 | +22,072 |

## Reading
- For a store of this size (about 1.15 million USD per year), a 10 percent lift pays back in about 15 months, not within the first year. The change only clears year one if it works better than 12.9 percent or costs less than about 31,000 USD.
- Cost and lift decide the outcome. Decay and traffic matter much less.
- The A/B result links to this: the simulated test had a 95 percent interval of 2 to 14 percent for the relative lift, which spans loss-making and profitable outcomes. A recommendation would be to ship only if the change is cheap, or to run a longer test to narrow the interval.
- A larger business would see the same percentage lift produce proportionally more profit, so scale changes the conclusion more than any other factor.

## Limits
- The cost, margin, seasonality and decay values are assumptions, and the cost drives the result.
- No discounting, no cannibalisation, no effect on returns or customer lifetime value.
- One-at-a-time sensitivity ignores combinations; the scenarios and the grid cover some of them.
