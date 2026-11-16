# Simulated A/B test result

**This is a simulation.** Users and baseline behaviour are real (GA4 sample, 269,792 users). The treatment effect is planted by the script `notebooks/02_ab_simulation.py`, so the numbers below validate the method and do not describe a real product change.

## Setup
- Assignment: same hash method as the A/A test, seed 2024, 50/50.
- Planted effect: each non-buyer in treatment becomes a buyer with probability 0.167 percent, which gives an expected 10 percent relative lift in purchase conversion. New buyers get a revenue value drawn from real buyers.
- Primary metric: purchase conversion per user. Guardrail: revenue per user. Alpha 0.05.
- Decision rule: ship if the primary metric improves significantly and the guardrail is not significantly worse.

## Single experiment
| Item | Result |
|---|---|
| SRM check | p = 0.309 (control 134,632, treatment 135,160), no problem |
| Conversion | control 1.659 percent, treatment 1.790 percent |
| Difference | +0.131 percentage points, 95 percent CI [0.033, 0.229] |
| Relative lift | 7.9 percent (planted 10 percent), p = 0.0089 |
| Revenue per user | control 1.366, treatment 1.459, difference +0.093, bootstrap CI [-0.036, 0.228] |
| Decision | Ship |

The estimate (7.9 percent) is below the planted 10 percent, but the interval is wide, so this is normal sampling noise. A single experiment never returns the exact true effect.

## Power check (300 repeated experiments)
- Share significant on the primary metric: 90.7 percent. Theory (`01_power_analysis.md`): 91.3 percent. They agree.
- Mean estimated relative lift over the runs: 10.2 percent, close to the planted 10 percent (no bias).
- The revenue test flags a difference in 50.3 percent of runs. This is expected here: the planted buyers also add revenue, so revenue per user truly rises. The guardrail only blocks a release when revenue is significantly worse, which did not happen.

## Limits
- The effect is planted, so this proves the pipeline detects a known effect, not that any real change works.
- New buyers copy the revenue of existing buyers, so the revenue effect is a direct consequence of the assumption.
- A real experiment would run for whole weeks and check novelty effects, which a simulation cannot show.
