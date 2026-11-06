# Metric definitions

Data: GA4 sample, Google Merchandise Store, 2020-11-01 to 2021-01-31. Variant assignment is simulated (see README).

## Unit and population
- **Unit of randomization and analysis:** the user (`user_pseudo_id`). One row per user in the analysis table. Events and sessions are never the unit, because a user must stay in one variant.
- **Population:** every user with at least one `page_view` in the window (269,792 users in the first count).
- **Assignment:** deterministic hash of `user_pseudo_id`, 50/50 split into control and treatment. Same user always lands in the same group.

## Primary metric
**Purchase conversion rate per user**
- Definition: share of users with at least one `purchase` event in the window.
- Per user value: 1 if the user has one or more `purchase` events, else 0.
- Baseline from the first count: 4,419 / 269,792, about 1.64 percent.
- Why: one clear yes or no per user, it is the business goal, and it avoids counting repeated purchases twice. Raw `purchase` events (5,692) are not used, since one user can buy more than once (seen on 2020-11-06).
- Test: two proportion z test, plus confidence interval for the difference.

## Guardrail metric
**Revenue per user (USD)**
- Definition: sum of `ecommerce.purchase_revenue_in_usd` over the user's `purchase` events, 0 for users without a purchase.
- Role: must not get worse while the primary metric improves. For example, a variant could raise conversion by pushing cheaper orders.
- Caution: the distribution is very skewed (most users are 0, a few spend a lot). Use a bootstrap confidence interval or a rank based test, and report the median of buyers separately. A plain t test is not enough.

## Secondary metrics (diagnostic, not decision metrics)
| Metric | Definition |
|---|---|
| Add to cart rate | users with `add_to_cart` / users |
| Checkout rate | users with `begin_checkout` / users with `add_to_cart` |
| Purchase rate among cart users | users with `purchase` / users with `add_to_cart` |

These locate where in the funnel a change happens.

## Data quality checks before any test
1. **SRM (sample ratio mismatch):** observed group sizes against the planned 50/50 with a chi square test. A failure means the assignment or the data is broken.
2. **A/A test:** split the same users by two different hash seeds, repeat many times. About 5 percent of runs should be significant at alpha 0.05.
3. **No users in both groups.**
4. **Revenue is NULL for non purchase events:** sum only over `purchase` events.

## Baseline values (from `growth_lab.user_level`, built by `sql/04_user_level.sql`)
| Item | Value |
|---|---|
| Users | 269,792 |
| Buyers | 4,419 |
| Purchase conversion | 1.638 percent |
| Purchase events | 5,692 (about 1.29 per buyer) |
| Total revenue | 362,165 USD |
| Revenue per user | 1.342 USD |
| Revenue per buyer | 81.96 USD |
| Users with add to cart | 12,544 |
| Users with begin checkout | 9,715 |

Check: 0.01638 x 81.96 = 1.342, so revenue per user equals conversion times revenue per buyer.

## Known limitations
- Users are followed over three months and assigned once at the start. A real experiment assigns at first exposure and counts only events after it. This simplification is stated in the readout.
- Conversion is per user over the whole window, not per session.
- The sample dataset is a sample of a real store, not the full traffic.
