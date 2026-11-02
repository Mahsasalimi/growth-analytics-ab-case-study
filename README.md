# Growth Analytics: A/B Test Case Study on GA4 E-commerce Data

An end to end growth analytics case study on the public Google Analytics 4 sample dataset (Google Merchandise Store, 2020-11-01 to 2021-01-31, 269,792 users). It covers metric design, sample size and power, an A/A test, a simulated A/B test, funnel and segment analysis, and a business case with sensitivity analysis.

## What is real and what is simulated
| Part | Status |
|---|---|
| User events, purchases, revenue, funnel, segments | Real (public GA4 sample) |
| Assignment to control and treatment | Simulated: deterministic hash of `user_pseudo_id` with a seed |
| Treatment effect in the A/B test | **Planted by me** (10 percent relative lift in conversion). It validates the method, it does not describe a real product change |
| Business case inputs: margin, cost, seasonality, decay | **Assumptions**, labelled in the script |

The dataset contains no experiment. Data terms are on the BigQuery public dataset page of Google.

Data source: the Google Analytics 4 sample e-commerce dataset (`bigquery-public-data.ga4_obfuscated_sample_ecommerce`), provided by Google through the BigQuery public datasets program. Documentation: https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset. This repository does not redistribute the dataset. It contains queries, code and small aggregated results only.

## Key results
- **Baseline:** 269,792 users, 4,419 buyers, purchase conversion 1.64 percent, revenue per user 1.34 USD.
- **Power:** detecting a 10 percent relative lift needs about 98,900 users per arm. With all users split 50/50, power is about 91 percent ([docs/01](docs/01_power_analysis.md)).
- **A/A test, 1,000 random splits:** false positive rates 4.5 percent (primary), 5.0 percent (guardrail), 4.2 percent (SRM). All inside the expected 3.7 to 6.4 percent range ([docs/03](docs/03_aa_test_result.md)).
- **Simulated A/B:** estimated lift 7.9 percent (95% CI for the difference 0.03 to 0.23 percentage points), SRM clean, guardrail not worse, decision ship. Over 300 repeated runs the test found the planted effect 90.7 percent of the time, against 91.3 percent in theory ([docs/04](docs/04_ab_simulation_result.md)).
- **Funnel:** 4.65 percent add to cart, 3.6 percent begin checkout, 1.64 percent purchase. More than half of users who begin checkout do not buy. 34 percent of buyers have no add to cart event, so the funnel is not a strict sequence in this data ([docs/05](docs/05_funnel_segments.md)).
- **Segments:** device and country barely differ. Referral traffic converts better than organic (1.86 vs 1.53 percent), a descriptive finding only.
- **Business case:** under the stated assumptions a 10 percent lift pays back in about 15 months, and the break-even lift for year one is 12.9 percent. Implementation cost and lift drive the result most ([docs/06](docs/06_business_case.md)).

## Method in short
- Unit: the user. Primary metric: purchase conversion per user. Guardrail: revenue per user. Definitions in [docs/02](docs/02_metric_definitions.md).
- Tests: two proportion z test, SRM check against 50/50, Welch test and bootstrap interval for revenue per user.
- Decision rule: ship if the primary metric improves significantly and the guardrail is not significantly worse.

## Figures
![A/A p-values](docs/figures/aa_pvalue_hist.png)
![Funnel and segments](docs/figures/funnel_segments.png)
![Sensitivity](docs/figures/business_case_tornado.png)

## Structure
- `sql/` BigQuery queries (event counts, parameter keys, user level table, segments)
- `notebooks/` Python scripts, run in order: `00_connect_test.py`, `01_aa_test.py`, `02_ab_simulation.py`, `03_funnel_segments.py`, `04_business_case.py`
- `docs/` method notes and results, `docs/figures/` charts
- `data/` small aggregated outputs only. Raw user level data is cached locally in `data/cache/` and is not committed.

## How to reproduce
1. Create a Google Cloud project (BigQuery sandbox is enough, no billing) and set its id in the scripts.
2. Create the dataset `growth_lab` in location US and run `sql/04_user_level.sql` to build `user_level`.
3. `pip install -r requirements.txt`, then run the notebooks in order. The first run opens a browser for Google sign in (BigQuery access only).

## Limitations
- The A/A splits reuse the same users, so runs are not independent and the expected range is approximate.
- The planted effect copies revenue from existing buyers, so the revenue effect follows from the assumption.
- First touch traffic medium is based on the first event inside the three month window.
- The sample covers one store and includes the holiday season, so results do not transfer to other businesses.
- The business case does not include discounting, cannibalisation or customer lifetime value.
