"""Compare the Etsy semantic metric expressions with the audited USD snapshot."""

import argparse
import json
import math
from pathlib import Path
import re
import sqlite3

import yaml

from verify_snapshot import ROOT, SUMMARY, verify


def metric_query(table, date_expression):
    schema = yaml.safe_load((ROOT / "dbt/models/marts/schema.yml").read_text())
    model = next(m for m in schema["models"] if m["name"] == "mart_looker_studio_gtm")
    templates = {
        "count_distinct": "count(distinct {})",
        "sum": "sum({})",
        "average": "avg({})",
    }
    columns = [
        f"{templates[metric['agg']].format(metric['expr'])} as {metric['name']}"
        for metric in model["metrics"]
    ]
    return (
        "select " + ",\n       ".join(columns)
        + f"\nfrom {table}\nwhere collection_date = {date_expression} and currency = 'USD'"
    )


def query_export(source, date):
    verify(source)
    data = json.loads(source.read_text())
    opportunities = {row["segment_key"]: row for row in data["opportunities"]}
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("""
            create table snapshots (
                collection_date text, currency text, listing_id integer,
                is_segment_representative boolean, recommended_decision text,
                evidence_score real, shop_metrics_collection_date text, listing_price real
            )
        """)
        db.executemany(
            "insert into snapshots values (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                (
                    row["collection_date"], row["currency"], row["listing_id"],
                    row["competitor_rank"] == 1, segment["recommended_decision"],
                    segment["evidence_score"],
                    # The historical export omitted the exact shop snapshot date.
                    # A populated shop_sales field is the offline coverage proxy.
                    row["collection_date"] if row["shop_sales"] is not None else None,
                    row["listing_price"],
                )
                for row in data["competitors"]
                for segment in (opportunities[row["segment_key"]],)
            ),
        )
        return dict(db.execute(metric_query("snapshots", "?"), (date,)).fetchone())


def query_bigquery(table, date):
    from google.cloud import bigquery

    if not re.fullmatch(r"[\w-]+\.\w+\.\w+", table):
        raise ValueError("Expected a project.dataset.table BigQuery identifier")
    client = bigquery.Client(project=table.split(".")[0])
    config = bigquery.QueryJobConfig(
        query_parameters=[bigquery.ScalarQueryParameter("snapshot_date", "DATE", date)]
    )
    job = client.query(metric_query(f"`{table}`", "@snapshot_date"), job_config=config, retry=None, timeout=20)
    return dict(next(iter(job.result(timeout=30))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--source", type=Path, help="Private historical JSON export")
    source.add_argument("--table", help="Existing BigQuery project.dataset.table")
    args = parser.parse_args()
    baseline = json.loads(SUMMARY.read_text())["dashboard_usd"]
    date = baseline["collection_date"]
    if args.source:
        actual = query_export(args.source, date)
        print("Offline SQL on the hash-verified export; coverage uses the shop_sales proxy.")
    else:
        actual = query_bigquery(args.table, date)
        print("Read-only SQL on the BigQuery GTM mart; coverage uses the shop snapshot date.")
    expected = {
        "etsy_distinct_listings": baseline["listing_rows"],
        "etsy_market_segments": baseline["segments"],
        "etsy_source_segments": baseline["decisions"]["SOURCE"],
        "etsy_test_segments": baseline["decisions"]["TEST"],
        "etsy_validate_segments": baseline["decisions"]["VALIDATE"],
        "etsy_shop_metrics_coverage": baseline["shop_coverage_pct"] / 100,
    }
    failures = []
    for metric, previous in expected.items():
        current = actual[metric]
        passed = current is not None and math.isclose(current, previous, rel_tol=0, abs_tol=1e-12)
        print(f"{'PASS' if passed else 'FAIL'} {metric}: actual={current}, previous={previous}")
        if not passed:
            failures.append(metric)
    for metric in actual.keys() - expected.keys():
        print(f"INFO {metric}: actual={actual[metric]} (no audited comparison value)")
    if failures:
        raise SystemExit(f"{date} USD snapshot: {len(failures)} metric(s) changed")
    print(f"{date} USD snapshot: all {len(expected)} audited metrics match")


if __name__ == "__main__":
    main()
