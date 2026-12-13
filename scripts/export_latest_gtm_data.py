from __future__ import annotations

import json
import os
import argparse
from decimal import Decimal
from pathlib import Path

from google.cloud import bigquery


PROJECT = os.environ.get("GCP_PROJECT_ID", "")
DATASET = os.environ.get("BQ_ANALYTICS_DATASET", "etsy_analytics")


def clean(value):
    if isinstance(value, Decimal):
        return float(value)
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def records(rows):
    return [{key: clean(value) for key, value in dict(row).items()} for row in rows]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", help="Output JSON path; defaults to output/exports/gtm-data-<date>.json")
    args = parser.parse_args()
    if not PROJECT:
        raise ValueError("Missing GCP_PROJECT_ID")

    table = f"`{PROJECT}.{DATASET}.mart_looker_studio_gtm`"
    client = bigquery.Client(project=PROJECT)
    latest_date = next(iter(client.query(f"select max(collection_date) d from {table}").result()))["d"]
    if latest_date is None:
        raise RuntimeError("No collection date found in the dashboard table")

    opportunities_sql = f"""
select
  collection_date, segment_key, product_type, style, material_normalized,
  color_family, currency, market_decision, market_opportunity_score,
  recommended_decision, evidence_score, evidence_quality,
  demand_score, competition_score, price_power_score,
  segment_listing_count, segment_shop_count, segment_price_p25,
  segment_median_price, segment_price_p75
from {table}
where collection_date = @latest_date and is_segment_representative
order by market_opportunity_score desc, segment_listing_count desc
"""

    competitors_sql = f"""
select
  collection_date, segment_key, market_decision, market_opportunity_score,
  product_type, style, material_normalized, color_family,
  competitor_rank, competitor_position, listing_id, listing_title, listing_url,
  currency, listing_price, segment_median_price, price_vs_segment_median_pct,
  num_favorers, favorite_percentile, shop_id, shop_name, shop_country,
  shipping_from_country, shop_sales, shop_review_count, shop_rating,
  shop_sales_velocity, handmade_signal, made_in_mexico_signal
from {table}
where collection_date = @latest_date
order by market_opportunity_score desc, segment_key, competitor_rank
"""

    job_config = bigquery.QueryJobConfig(
        query_parameters=[bigquery.ScalarQueryParameter("latest_date", "DATE", latest_date)]
    )
    opportunities = records(client.query(opportunities_sql, job_config=job_config))
    competitors = records(client.query(competitors_sql, job_config=job_config))

    summary = {
    "collection_date": clean(latest_date),
    "opportunity_segments": len(opportunities),
    "competitor_listings": len(competitors),
    "source_candidates": sum(row["market_decision"] == "SOURCE_CANDIDATE" for row in opportunities),
    "test_candidates": sum(row["market_decision"] == "TEST_CANDIDATE" for row in opportunities),
    "watch_segments": sum(row["market_decision"] == "WATCH" for row in opportunities),
    "avoid_segments": sum(row["market_decision"] == "AVOID" for row in opportunities),
    "evidence_adjusted_source": sum(row["recommended_decision"] == "SOURCE" for row in opportunities),
    "evidence_adjusted_test": sum(row["recommended_decision"] == "TEST" for row in opportunities),
    "evidence_adjusted_validate": sum(row["recommended_decision"] == "VALIDATE" for row in opportunities),
    "evidence_adjusted_watch": sum(row["recommended_decision"] == "WATCH" for row in opportunities),
    "evidence_adjusted_avoid": sum(row["recommended_decision"] == "AVOID" for row in opportunities),
    "otomi_style_rows": sum(row["style"] == "otomi" for row in competitors),
    "score_formula": "60% Demand + 10% Price Power + 30% Competition Advantage",
    }

    output = Path(args.output or f"output/exports/gtm-data-{latest_date.isoformat()}.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"summary": summary, "opportunities": opportunities, "competitors": competitors}, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
