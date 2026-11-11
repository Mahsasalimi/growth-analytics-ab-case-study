# A/A test result

Script: `notebooks/01_aa_test.py`. Data: `growth_lab.user_level` (269,792 users, 4,419 buyers). Output: `data/aa_test_results.csv`, `docs/figures/aa_pvalue_hist.png`.

## Method
- Same users split into two groups 1000 times, one seed per split. No treatment, so there is no true effect.
- Assignment: md5 of `user_pseudo_id` gives a stable 64 bit number, mixed with the seed by splitmix64, lowest bit is the group. Same user and seed always give the same group.
- Tests per split: two proportion z test on purchase conversion (primary), Welch t test on revenue per user (guardrail), and an SRM check against 50/50.
- Alpha 0.05. If the pipeline is valid, about 5 percent of splits should be significant and p-values should be close to uniform.

## Result
| Test | Significant splits | KS test vs uniform (p) |
|---|---|---|
| Primary: purchase conversion | 4.5 percent | 0.304 |
| Guardrail: revenue per user | 5.0 percent | 0.349 |
| SRM check | 4.2 percent | 0.749 |

- Expected range for a valid pipeline: 3.7 to 6.4 percent (95 percent binomial range for 1000 runs). All three rates are inside it.
- Group sizes ranged from 134,056 to 135,720 users in group 1 (of 269,792), consistent with a 50/50 split.

## Reading
No sign of a problem in the assignment, the tests or the data at this sample size. The pipeline is ready for the simulated A/B test.

## Limits
- The 1000 splits reuse the same users, so the runs are not independent. The binomial range and the KS test are therefore approximate.
- A/A checks false positives only. Power for a real effect is covered in `01_power_analysis.md` and tested with a planted effect in the next step.
- Revenue is heavy tailed. The Welch test is acceptable here because n is large, but the A/B step uses a bootstrap interval for the guardrail as well.
