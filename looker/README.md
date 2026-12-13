# Looker setup

This folder is a deployable starting point for a Looker project backed by the dbt marts.

1. Run dbt so `mart_sourcing_opportunities` and `mart_competitor_listings` exist in BigQuery.
2. Copy this `looker/` folder into a Looker project (or connect the repository in Looker Development Mode).
3. Replace `YOUR_BIGQUERY_CONNECTION` in `etsy_sourcing.model.lkml` with the Looker BigQuery connection name.
4. Replace `YOUR_GCP_PROJECT.YOUR_DBT_DATASET` in both view files with the dbt target project and dataset.
5. Validate LookML, deploy, and open **Etsy GTM Command Center**.

## How to read the dashboard

- Start with **GTM Decision** and **Opportunity Score** to shortlist segments.
- Prefer high demand with low-to-moderate competition on the opportunity map.
- Check the price band and competitor detail before acting. A high score is a screening signal, not a purchase order.
- `PROVEN_PREMIUM` means a listing is in the top quartile of favorites while pricing at or above the segment median.
- `DEMAND_LEADER` means top-quartile favorites without a premium price.
- Favorites and shop sales velocity are observable demand proxies; neither is listing-level unit sales.

For a useful first view, set Snapshot Date to the latest complete collection date and keep SOURCE, TEST, and WATCH selected.
