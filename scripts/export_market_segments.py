from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

from google.cloud import bigquery


def main() -> None:
    parser = argparse.ArgumentParser(description="Export the latest evidence-adjusted market segments from BigQuery.")
    parser.add_argument("--output", help="Output CSV path; defaults to output/exports/market-segments-<date>.csv")
    args = parser.parse_args()

    project = os.environ.get("GCP_PROJECT_ID", "")
    dataset = os.environ.get("BQ_ANALYTICS_DATASET", "etsy_analytics")
    if not project:
        raise ValueError("Missing GCP_PROJECT_ID")

    client = bigquery.Client(project=project)
    table = f"`{project}.{dataset}.mart_opportunity_evidence`"
    latest_date = next(iter(client.query(f"select max(collection_date) d from {table}").result()))["d"]
    if latest_date is None:
        raise RuntimeError("No collection date found in the market segments table")
    query = f"""
        select *
        from {table}
        where collection_date = @latest_date
        order by
          case recommended_decision
            when 'SOURCE' then 1 when 'TEST' then 2 when 'VALIDATE' then 3
            when 'WATCH' then 4 else 5 end,
          evidence_score desc,
          market_opportunity_score desc
    """
    job_config = bigquery.QueryJobConfig(
        query_parameters=[bigquery.ScalarQueryParameter("latest_date", "DATE", latest_date)]
    )
    rows = [dict(row) for row in client.query(query, job_config=job_config).result()]
    output = Path(args.output or f"output/exports/market-segments-{latest_date.isoformat()}.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise RuntimeError(f"No market segments found for {latest_date}")
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print({"collection_date": latest_date.isoformat(), "rows": len(rows), "output": str(output)})


if __name__ == "__main__":
    main()

