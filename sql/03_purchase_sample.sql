-- Look at a few purchase events: user, session id (pulled out of the event_params array) and revenue.
-- The scalar subquery picks one key from the array of the same row.
SELECT user_pseudo_id,
       (SELECT value.int_value
        FROM UNNEST(event_params)
        WHERE key = 'ga_session_id') AS session_id,
       ecommerce.purchase_revenue_in_usd AS revenue
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_20201106`
WHERE event_name = 'purchase'
LIMIT 10;
-- Finding: one user can have two purchase events in the same session (user 8504426.1216196705, revenue 96 and 92).
-- So purchase events are not the same as purchasing users: always COUNT(DISTINCT user_pseudo_id).
