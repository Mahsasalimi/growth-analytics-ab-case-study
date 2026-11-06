-- One row per user. Built once in our own project, then used for A/A and A/B analysis.
-- The dataset location must be US, the same as the public GA4 sample.
CREATE SCHEMA IF NOT EXISTS `ga4-growth-515713.growth_lab`
OPTIONS (location = 'US');

CREATE OR REPLACE TABLE `ga4-growth-515713.growth_lab.user_level` AS
SELECT
  user_pseudo_id,
  MAX(IF(event_name = 'purchase', 1, 0))                         AS purchased,       -- primary metric input (0 or 1)
  COUNTIF(event_name = 'purchase')                               AS n_purchases,     -- for segmentation later
  SUM(IF(event_name = 'purchase',
         IFNULL(ecommerce.purchase_revenue_in_usd, 0), 0))       AS revenue,         -- guardrail input (USD)
  MAX(IF(event_name = 'add_to_cart', 1, 0))                      AS added_to_cart,   -- funnel flags
  MAX(IF(event_name = 'begin_checkout', 1, 0))                   AS began_checkout,
  MIN(PARSE_DATE('%Y%m%d', event_date))                          AS first_event_date
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY user_pseudo_id
HAVING COUNTIF(event_name = 'page_view') > 0;                    -- population: users with at least one page_view

-- Checks to run after the build:
--   SELECT COUNT(*) AS users, SUM(purchased) AS buyers, SUM(revenue) AS revenue FROM `ga4-growth-515713.growth_lab.user_level`;
--   Expected: users about 269,792 and buyers about 4,419 (from the first event count).
