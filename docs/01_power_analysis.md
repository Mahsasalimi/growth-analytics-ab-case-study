# Sample size and power (first pass)

Source: `data/event_counts.csv`, from `sql/01_event_counts.sql` on the GA4 sample (2020-11-01 to 2021-01-31).

## Baseline
- Users (distinct `user_pseudo_id` on `page_view`): 269,792
- Purchasers (`purchase`): 4,419
- Baseline purchase conversion per user: about 1.64 percent
- Note: users are counted over the whole period, so this is a per user conversion, not per session.

## Test settings
Two sided z test for two proportions, alpha 0.05, power 0.80, 50/50 split.

| Relative lift (MDE) | Users per arm | Total users needed | Share of all users | Power with all users |
|---|---|---|---|---|
| 5 percent | 386,342 | 772,684 | 286 percent | 38 percent |
| 10 percent | 98,899 | 197,798 | 73 percent | 91 percent |
| 15 percent | 44,982 | 89,965 | 33 percent | about 100 percent |
| 20 percent | 25,880 | 51,759 | 19 percent | about 100 percent |

## Reading
- The dataset can detect a relative lift of about 10 percent or more in purchase conversion. A 5 percent lift is not detectable here.
- Planned simulation: planted lift of 10 to 15 percent, labelled as simulation in the README and the readout.
- The A/A test uses the full user base and should show about 5 percent false positives over repeated hash splits.

## Next
- Check the GA4 schema (session id in `event_params`, `traffic_source`, `ecommerce`).
- Define the guardrail metric and the exact primary metric.
