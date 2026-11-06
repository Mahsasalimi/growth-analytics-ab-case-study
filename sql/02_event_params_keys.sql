-- Which keys exist inside the REPEATED RECORD column event_params (one day sample).
-- UNNEST turns each array element into its own row.
SELECT ep.key AS param_key,
       COUNT(*) AS n
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_20201106`,
     UNNEST(event_params) AS ep
GROUP BY param_key
ORDER BY n DESC;
-- Result: ga_session_id, ga_session_number and page_location are present on all 49,004 events of the day.
-- transaction_id, value, currency, tax appear only on purchase related events.
