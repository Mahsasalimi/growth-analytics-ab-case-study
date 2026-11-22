# Funnel and segmentation (real data, no simulation)

Script: `notebooks/03_funnel_segments.py`, query: `sql/05_user_segments.sql`. Output: `data/funnel.csv`, `data/segments.csv`, `docs/figures/funnel_segments.png`. Population: 269,792 users with at least one page view, 2020-11-01 to 2021-01-31. Segments use first-touch attributes of each user.

## Funnel (users)
| Step | Users | Of all users | Of previous step |
|---|---|---|---|
| page_view | 269,792 | 100% | |
| add_to_cart | 12,544 | 4.65% | 4.65% |
| begin_checkout | 9,715 | 3.60% | 77.5% |
| purchase | 4,419 | 1.64% | 45.5% |

- The biggest loss is the first step (95% never add to cart). The second biggest is checkout to purchase: more than half of the users who start checkout do not buy.
- Data caveat: 34% of buyers have no add_to_cart event, although every buyer has begin_checkout. So the funnel is not a strict sequence in this dataset (users can reach checkout without a recorded cart event). Percentages "of previous step" for the cart step are therefore a lower bound for cart behaviour, and the checkout to purchase step is the most reliable one.

## Segments
| Segment | Users | Conversion (95% CI) | Revenue per user | Checkout to purchase |
|---|---|---|---|---|
| Desktop | 156,695 | 1.61% (1.55-1.67) | 1.32 | 45.0% |
| Mobile | 107,031 | 1.68% (1.61-1.76) | 1.38 | 46.2% |
| Tablet | 6,066 | 1.63% (1.34-1.98) | 1.24 | 45.6% |
| United States | 118,333 | 1.64% | 1.36 | 45.1% |
| Canada | 20,242 | 1.75% | 1.62 | 46.5% |
| India | 25,331 | 1.60% | 1.38 | 46.2% |
| Other countries | 91,997 | 1.62% | 1.26 | 45.3% |
| Referral | 39,939 | 1.86% (1.73-2.00) | 1.55 | 47.2% |
| Organic | 101,659 | 1.53% (1.46-1.61) | 1.22 | 44.6% |
| CPC | 14,270 | 1.53% (1.34-1.74) | 1.28 | 47.1% |
| (none) / direct | 64,023 | 1.58% | 1.31 | 44.1% |

## Reading
- Device and country barely differ. The confidence intervals overlap, so a different design per device or country is not supported by this data.
- Referral converts better than organic: 1.86% against 1.53%, with non-overlapping intervals. It is the one segment difference that looks real. It is a descriptive finding, not proof that referral traffic causes more purchases.
- The medium "(data deleted)" (2,826 users, 7.4% conversion) is a placeholder value in this sample dataset and not a real channel. It is excluded from the interpretation.
- Many segments tested at once means some gaps appear by chance. Only the referral gap is large enough to mention.

## Limits
- First-touch medium is based on the first event inside the 3 month window, so users who arrived earlier may be mislabelled.
- Revenue per user is heavy tailed; segment RPU differences are not tested here.
- This dataset is a 2020-21 sample of an online merchandise store, so the figures are about that store only.
