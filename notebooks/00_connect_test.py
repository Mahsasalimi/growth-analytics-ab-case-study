"""Connection test: read a tiny summary from our own BigQuery table.
The first run opens a browser window for Google sign in (read access to BigQuery only).
"""
import pandas_gbq

PROJECT_ID = "ga4-growth-515713"

df = pandas_gbq.read_gbq(
    "SELECT COUNT(*) AS users, SUM(purchased) AS buyers "
    "FROM `ga4-growth-515713.growth_lab.user_level`",
    project_id=PROJECT_ID,
    location="US",
)
print(df)
