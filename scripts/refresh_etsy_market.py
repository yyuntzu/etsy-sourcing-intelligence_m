"""Refresh and publish an Etsy market snapshot after validating a staged build."""
from argparse import ArgumentParser
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
import fcntl
from hashlib import sha256
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from google.api_core.exceptions import Conflict, NotFound
from google.cloud import bigquery
import yaml

from scripts.report_etsy_market import DECISIONS, export_paths, latest_export_day, read_snapshot, write_brief
from src.etsy_sourcing.bq_loader import LISTING_SCHEMA, SHOP_SCHEMA
from src.etsy_sourcing.client import EtsyAPIError, EtsyClient, EtsyQuotaExceeded, EtsyThrottled
from src.etsy_sourcing.collector import collect, load_config
from src.etsy_sourcing.settings import Settings

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/queries.yaml"
EXPORTS = ROOT / "output/exports"
RUNS = ROOT / "output/refresh-runs"
DASHBOARD = "mart_looker_studio_gtm"
SEGMENTS = "mart_opportunity_evidence"
logger = logging.getLogger(__name__)


def json_lines(path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def write_json(path, value):
    temporary = path.with_suffix(".json.partial")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def collect_shops(api, shop_file, listing_shops, collected_at):
    partial = shop_file.with_suffix(".jsonl.partial")
    shop_file.parent.mkdir(parents=True, exist_ok=True)
    done = {row["shop_id"] for row in json_lines(partial)} if partial.exists() else set()
    ordered = sorted(listing_shops, key=lambda shop: (-len(listing_shops[shop]), shop))
    with partial.open("a", encoding="utf-8") as handle:
        for shop in ordered:
            if shop in done:
                continue
            try:
                payload = api.get_shop(shop)
            except (EtsyQuotaExceeded, EtsyThrottled) as exc:
                logger.warning("Shop enrichment stopped after %s successful shops: %s", len(done), exc)
                break
            except EtsyAPIError:
                logger.warning("Could not collect shop %s.", shop)
                continue
            row = {"collection_timestamp": datetime.now(timezone.utc).isoformat(),
                   "collection_date": str(collected_at.date()), "source": "etsy_open_api_v3",
                   "shop_id": shop, "raw_json": payload}
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()
            done.add(shop)
            if len(done) % 100 == 0:
                logger.info("Collected fresh metrics for %s/%s shops.", len(done), len(ordered))
    partial.replace(shop_file)


def collect_snapshot(settings, collected_at, run):
    day = collected_at.date()
    config = load_config(str(CONFIG))
    queries = {query["query_id"] for query in config["queries"]}
    partition = f"collection_date={day}"
    listings_dir = settings.raw_data_dir / "listings" / partition
    shop_file = settings.raw_data_dir / "shops" / partition / "shops.jsonl"

    fingerprint = sha256(CONFIG.read_bytes()).hexdigest()
    marker = run / "collection-plan.json"
    current_plan = {"collection_date": str(day), "config_sha256": fingerprint}
    if marker.exists():
        if json.loads(marker.read_text(encoding="utf-8")) != current_plan:
            raise ValueError("Search configuration changed during this snapshot. Review the run before resuming.")
    else:
        if any(listings_dir.glob("*.jsonl")) or shop_file.exists() or shop_file.with_suffix(".jsonl.partial").exists():
            raise ValueError("Today's local data already exists outside this run. Review it before starting a refresh.")
        write_json(marker, current_plan)

    api = EtsyClient(settings, request_interval=0.35)
    collect(str(CONFIG), skip_shop_details=True, client=api, collected_at=collected_at, resume_listings=True)
    files = sorted(listings_dir.glob("*.jsonl"))
    if not queries or {file.stem for file in files} != queries:
        raise ValueError("Collection did not cover all configured searches.")

    observed_keys = set()
    listing_shops = defaultdict(set)
    for file in files:
        for row in json_lines(file):
            key = (row["query_id"], row["listing_id"])
            if row["collection_date"] != str(day) or key[0] != file.stem or key[1] is None or key in observed_keys:
                raise ValueError(f"Invalid or duplicate listing observation in {file.name}.")
            observed_keys.add(key)
            if row["shop_id"] is not None:
                listing_shops[row["shop_id"]].add(row["listing_id"])
    if not observed_keys:
        raise ValueError("Etsy returned no listing observations.")

    if config.get("collection", {}).get("fetch_shop_details", True) and not shop_file.exists():
        collect_shops(api, shop_file, listing_shops, collected_at)
    shop_ids = set()
    if shop_file.exists():
        for row in json_lines(shop_file):
            shop = row["shop_id"]
            if row["collection_date"] != str(day) or shop not in listing_shops or shop in shop_ids:
                raise ValueError("Invalid or duplicate shop observation.")
            shop_ids.add(shop)

    summary = {"configured_searches": len(queries), "listing_observations": len(observed_keys),
               "unique_listings": len({key[1] for key in observed_keys}),
               "observed_shops": len(listing_shops), "fresh_shops": len(shop_ids)}
    write_json(run / "collection-summary.json", summary)
    return files, ([shop_file] if shop_file.exists() else []), summary


def warehouse_query(client, location, sql, day=None, *, job_id=None):
    parameters = [bigquery.ScalarQueryParameter("snapshot", "DATE", day)] if day else []
    try:
        job = client.query(sql, location=location, job_id=job_id,
                           job_config=bigquery.QueryJobConfig(query_parameters=parameters))
    except Conflict:
        if job_id is None:
            raise
        job = client.get_job(job_id, location=location)
    return list(job.result())


def latest_dates(client, location, dataset):
    rows = warehouse_query(client, location, f"""
        SELECT (SELECT MAX(collection_date) FROM `{dataset}.{DASHBOARD}`) AS dashboard,
               (SELECT MAX(collection_date) FROM `{dataset}.{SEGMENTS}`) AS segments
    """)
    return rows[0].dashboard, rows[0].segments


def load_raw(client, location, table, day, sources, schema, expected, folder):
    def count_rows():
        return warehouse_query(client, location, f"""
            SELECT COUNT(*) AS n FROM `{table}` WHERE collection_date = @snapshot
        """, day)[0].n

    existing = count_rows()
    if expected == 0:
        if existing:
            raise ValueError(f"Unexpected rows for {day} in {table}.")
        return None

    job_id = f"etsy_refresh_{table.split('.')[1]}_{day:%Y%m%d}_{table.rsplit('.', 1)[-1]}"
    job_id = job_id.replace("-", "_")
    digest = sha256()
    with TemporaryDirectory(dir=folder) as directory:
        combined = Path(directory) / "combined.jsonl"
        with combined.open("wb") as output:
            for source in sources:
                with source.open("rb") as handle:
                    for row in handle:
                        normalized = row.rstrip(b"\r\n") + b"\n"
                        digest.update(normalized)
                        output.write(normalized)
        fingerprint = digest.hexdigest()[:32]
        try:
            job = client.get_job(job_id, location=location)
        except NotFound:
            if existing:
                raise ValueError(f"{table} has rows for {day} without a matching refresh job.")
            config = bigquery.LoadJobConfig(
                schema=schema, source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
                write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
                labels={"snapshot_hash": fingerprint},
            )
            try:
                with combined.open("rb") as handle:
                    job = client.load_table_from_file(handle, table, location=location, job_id=job_id, job_config=config)
            except Conflict:
                job = client.get_job(job_id, location=location)
        if (job.labels or {}).get("snapshot_hash") != fingerprint:
            raise ValueError(f"Existing job {job_id} used different input files.")
        job.result()
        if job.output_rows != expected or count_rows() != expected:
            raise ValueError(f"Load job {job_id} did not produce the expected {expected} rows.")
    logger.info("Verified %s rows in %s.", expected, table)
    return job_id


def warehouse_summary(client, location, dataset, day):
    rows = warehouse_query(client, location, f"""
        SELECT currency = 'USD' AS dashboard_scope, recommended_decision AS decision,
               COUNT(*) AS listings,
               COUNTIF(is_segment_representative) AS segments,
               COUNTIF(shop_metrics_collection_date IS NOT NULL) AS shop_covered,
               COUNTIF(shop_metrics_collection_date = @snapshot) AS shop_current
        FROM `{dataset}.{DASHBOARD}`
        WHERE collection_date = @snapshot
        GROUP BY 1, 2
    """, day)
    totals = warehouse_query(client, location, f"""
        SELECT COUNT(*) AS n, COUNT(DISTINCT listing_id) AS distinct_n
        FROM `{dataset}.{DASHBOARD}` WHERE collection_date = @snapshot
    """, day)[0]
    if not totals.n or totals.n != totals.distinct_n:
        raise ValueError("Warehouse snapshot is empty or has duplicate listing IDs.")
    decisions = dict.fromkeys(DECISIONS, 0)
    usd_decisions = decisions.copy()
    usd_listings = usd_shop_covered = usd_shop_current = 0
    for row in rows:
        decisions[row.decision] += row.segments
        if row.dashboard_scope:
            usd_decisions[row.decision] += row.segments
            usd_listings += row.listings
            usd_shop_covered += row.shop_covered
            usd_shop_current += row.shop_current
    return {"collection_date": str(day), "listings": totals.n, "usd_listings": usd_listings,
            "decisions": decisions, "usd_decisions": usd_decisions,
            "usd_shop_covered": usd_shop_covered, "usd_shop_current": usd_shop_current}


def dataset_env(settings, dataset):
    return {**os.environ, "GCP_PROJECT_ID": settings.gcp_project_id,
            "BQ_RAW_DATASET": settings.bq_raw_dataset, "BQ_ANALYTICS_DATASET": dataset,
            "DO_NOT_TRACK": "1", "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}


def run_dbt(settings, work_dataset, location, run):
    version = subprocess.check_output(["dbt", "--version"], text=True)
    local_state = ["--no-manage-state"] if version.splitlines()[0].startswith("dbt 2.") else []
    profiles = yaml.safe_load((ROOT / "dbt/profiles.yml").read_text(encoding="utf-8"))
    profile = profiles["etsy_sourcing"]
    target = profile["outputs"][profile["target"]]
    target.update(project=settings.gcp_project_id, dataset=work_dataset, location=location)
    with TemporaryDirectory(dir=run) as directory:
        temporary = Path(directory)
        (temporary / "profiles.yml").write_text(yaml.safe_dump(profiles), encoding="utf-8")
        options = ["--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(temporary),
                   "--target-path", str(run / "dbt-target"), *local_state]
        for command, selectors in [
            ("run", [f"+{DASHBOARD}"]),
            ("test", [f"+{DASHBOARD}", "assert_etsy_semantic_snapshot_grain"]),
        ]:
            logger.info("Running dbt %s in %s.", command, work_dataset)
            with (run / f"dbt-{command}.log").open("w", encoding="utf-8") as logfile:
                subprocess.run(["dbt", command, *options, "--select", *selectors], check=True,
                               env=dataset_env(settings, work_dataset), cwd=ROOT,
                               stdout=logfile, stderr=subprocess.STDOUT)


def export_snapshot(settings, dataset, folder, day):
    folder.mkdir(parents=True, exist_ok=True)
    for script, path in zip(("export_latest_gtm_data.py", "export_market_segments.py"), export_paths(folder, day)):
        subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--output", str(path)],
                       check=True, env=dataset_env(settings, dataset), cwd=ROOT, stdout=sys.stderr)


def matching_exports(folder, day, expected):
    summary, candidates = read_snapshot(folder, day)
    if any(expected[key] != value for key, value in summary.items()):
        raise ValueError("Local exports disagree with the verified BigQuery snapshot.")
    return candidates


def publish_snapshot(client, location, work, prod, day):
    statements = []
    for name in (DASHBOARD, SEGMENTS):
        destination = client.get_table(f"{prod}.{name}")
        source = client.get_table(f"{work}.{name}")
        schema = [(field.name, field.field_type, field.mode) for field in destination.schema]
        if sorted(schema) != sorted((field.name, field.field_type, field.mode) for field in source.schema):
            raise ValueError(f"Staged and live schemas differ for {name}.")
        columns = ", ".join(f"`{name}`" for name, _, _ in schema)
        statements.append(f"""
            SELECT IF(EXISTS (SELECT 1 FROM `{prod}.{name}` WHERE collection_date >= @snapshot),
                      ERROR('The target already contains this date or a later one'), 'Ready to publish');
            INSERT INTO `{prod}.{name}` ({columns})
            SELECT {columns} FROM `{work}.{name}` WHERE collection_date = @snapshot;
        """)
    job_id = f"etsy_publish_{prod.split('.')[-1]}_{day:%Y%m%d}".replace("-", "_")
    sql = "BEGIN TRANSACTION;\n" + "\n".join(statements) + "\nCOMMIT TRANSACTION;"
    logger.info("Publishing the verified %s snapshot.", day)
    warehouse_query(client, location, sql, day, job_id=job_id)
    return job_id


def refresh_market(settings, collected_at, run, *, verify_published=False):
    day = collected_at.date()
    client = bigquery.Client(project=settings.gcp_project_id)
    raw = client.get_dataset(f"{settings.gcp_project_id}.{settings.bq_raw_dataset}")
    live = client.get_dataset(f"{settings.gcp_project_id}.{settings.bq_analytics_dataset}")
    if raw.location.lower() != live.location.lower():
        raise ValueError("Both BigQuery datasets must use the same location.")
    location = raw.location
    raw_id = f"{raw.project}.{raw.dataset_id}"
    live_id = f"{live.project}.{live.dataset_id}"
    dashboard_day, segment_day = latest_dates(client, location, live_id)
    if dashboard_day != segment_day or (dashboard_day and dashboard_day > day):
        raise ValueError("Published tables disagree on the latest date or contain a future snapshot.")
    if verify_published and dashboard_day != day:
        raise ValueError(f"No published snapshot for {day}.")

    temporary_exports = run / "exports"
    report = {"collection_date": str(day), "bigquery_location": location,
              "dashboard_status": "live_data_verified_view_pending"}
    if dashboard_day != day:
        listings, shops, collection = collect_snapshot(settings, collected_at, run)
        report["collection"] = collection
        report["load_jobs"] = [
            job for job in (
                load_raw(client, location, f"{raw_id}.listings_raw", day, listings, LISTING_SCHEMA,
                         collection["listing_observations"], run),
                load_raw(client, location, f"{raw_id}.shops_raw", day, shops, SHOP_SCHEMA,
                         collection["fresh_shops"], run),
            ) if job
        ]
        work_dataset = f"{live.dataset_id}_etsy_work_{day:%Y%m%d}"
        work = f"{live.project}.{work_dataset}"
        work_config = bigquery.Dataset(work)
        work_config.location = location
        work_config.default_table_expiration_ms = int(timedelta(days=7).total_seconds() * 1000)
        client.create_dataset(work_config, exists_ok=True)
        run_dbt(settings, work_dataset, location, run)
        if latest_dates(client, location, work) != (day, day):
            raise ValueError("Staged tables have the wrong latest date.")
        staged = warehouse_summary(client, location, work, day)
        if staged["listings"] != collection["unique_listings"]:
            raise ValueError("Staged listing count disagrees with collection.")
        export_snapshot(settings, work_dataset, temporary_exports, day)
        matching_exports(temporary_exports, day, staged)
        report["publication_job"] = publish_snapshot(client, location, work, live_id, day)
        report["refresh_status"] = "published"
    else:
        report["refresh_status"] = "reused"

    if latest_dates(client, location, live_id) != (day, day):
        raise ValueError("Published dashboard and segment dates did not verify.")
    summary = warehouse_summary(client, location, live_id, day)
    if not all(path.is_file() for path in export_paths(temporary_exports, day)):
        if all(path.is_file() for path in export_paths(EXPORTS, day)):
            matching_exports(EXPORTS, day, summary)
        else:
            export_snapshot(settings, live.dataset_id, temporary_exports, day)
    if all(path.is_file() for path in export_paths(temporary_exports, day)):
        matching_exports(temporary_exports, day, summary)
        EXPORTS.mkdir(parents=True, exist_ok=True)
        for source, destination in zip(export_paths(temporary_exports, day), export_paths(EXPORTS, day)):
            source.replace(destination)
    return summary, report


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--existing", action="store_true", help="Validate local exports without contacting Etsy or GCP.")
    mode.add_argument("--verify-published", action="store_true", help="Verify today's published BigQuery data without refreshing it.")
    parser.add_argument("--date", type=date.fromisoformat, help="Use a specific local export date with --existing.")
    args = parser.parse_args()
    if args.date and not args.existing:
        parser.error("--date requires --existing")

    collected_at = datetime.now(timezone.utc)
    day = (args.date or latest_export_day(EXPORTS)) if args.existing else collected_at.date()
    run = RUNS / str(day)
    run.mkdir(parents=True, exist_ok=True)
    with (run / ".refresh.lock").open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.existing:
            summary, candidates = read_snapshot(EXPORTS, day)
            report = {"refresh_status": "local_exports_verified", "dashboard_status": "not_checked"}
        else:
            settings = Settings()
            if not settings.gcp_project_id:
                raise ValueError("Set GCP_PROJECT_ID before running a cloud refresh.")
            try:
                summary, report = refresh_market(settings, collected_at, run, verify_published=args.verify_published)
                candidates = matching_exports(EXPORTS, day, summary)
            except Exception as error:
                write_json(run / "last-failure.json", {"collection_date": str(day), "error_type": type(error).__name__})
                raise
        brief = write_brief(EXPORTS, day, summary, candidates)
        gt_data, segments = export_paths(EXPORTS, day)
        report.update(summary=summary, brief=str(brief), segment_csv=str(segments), gtm_json=str(gt_data))
        receipt = run / ("local-verification.json" if args.existing else "refresh-result.json")
        write_json(receipt, report)
        print(json.dumps({**report, "receipt": str(receipt)}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (EtsyAPIError, ValueError, FileNotFoundError, BlockingIOError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Etsy refresh stopped: {error}") from None
