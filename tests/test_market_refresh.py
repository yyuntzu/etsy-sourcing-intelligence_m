from datetime import datetime, timezone
from hashlib import sha256
from types import SimpleNamespace

from google.api_core.exceptions import NotFound
import pytest

from scripts import refresh_etsy_market as refresh


TODAY = datetime(2026, 12, 12, tzinfo=timezone.utc)
SETTINGS = SimpleNamespace(gcp_project_id="example", bq_raw_dataset="raw", bq_analytics_dataset="analytics")


def set_up_cloud(monkeypatch):
    def get_dataset(table):
        return SimpleNamespace(project="example", dataset_id=table.split(".")[-1], location="us-central1")

    warehouse = SimpleNamespace(get_dataset=get_dataset, create_dataset=lambda *args, **kwargs: None)
    monkeypatch.setattr(refresh.bigquery, "Client", lambda project: warehouse)


def test_verify_published_stops_before_collection_when_current_snapshot_is_missing(monkeypatch, tmp_path):
    set_up_cloud(monkeypatch)
    monkeypatch.setattr(refresh, "latest_dates", lambda *args: (None, None))

    with pytest.raises(ValueError, match="No published snapshot"):
        refresh.refresh_market(SETTINGS, TODAY, tmp_path, verify_published=True)


def test_existing_cloud_snapshot_is_reused(monkeypatch, tmp_path):
    set_up_cloud(monkeypatch)
    day = TODAY.date()
    monkeypatch.setattr(refresh, "latest_dates", lambda *args: (day, day))
    monkeypatch.setattr(refresh, "warehouse_summary", lambda *args: {"listings": 7})
    monkeypatch.setattr(refresh, "matching_exports", lambda *args: None)
    monkeypatch.setattr(refresh, "EXPORTS", tmp_path)
    for path in refresh.export_paths(tmp_path, day):
        path.touch()

    summary, receipt = refresh.refresh_market(SETTINGS, TODAY, tmp_path)

    assert summary["listings"] == 7
    assert receipt["refresh_status"] == "reused"


def test_failed_staging_check_does_not_publish(monkeypatch, tmp_path):
    set_up_cloud(monkeypatch)
    day = TODAY.date()
    snapshots = iter([(None, None), (day, day)])
    monkeypatch.setattr(refresh, "latest_dates", lambda *args: next(snapshots))
    monkeypatch.setattr(refresh, "collect_snapshot", lambda *args: (
        [], [], {"listing_observations": 7, "unique_listings": 7, "fresh_shops": 0},
    ))
    monkeypatch.setattr(refresh, "load_raw", lambda *args: None)
    monkeypatch.setattr(refresh, "run_dbt", lambda *args: None)
    monkeypatch.setattr(refresh, "warehouse_summary", lambda *args: {"listings": 6})

    with pytest.raises(ValueError, match="Staged listing count disagrees"):
        refresh.refresh_market(SETTINGS, TODAY, tmp_path)


def test_repeat_load_reuses_job_and_rejects_changed_payload(monkeypatch, tmp_path):
    data = tmp_path / "listing.jsonl"
    data.write_text('{"listing_id": 12}\n', encoding="utf-8")
    jobs = {}

    class Warehouse:
        def get_job(self, job_id, **kwargs):
            if job_id not in jobs:
                raise NotFound(job_id)
            return jobs[job_id]

        def load_table_from_file(self, handle, table, *, job_id, job_config, **kwargs):
            assert not jobs
            assert sha256(handle.read()).hexdigest()[:32] == job_config.labels["snapshot_hash"]
            job = SimpleNamespace(labels=job_config.labels, output_rows=1, result=lambda: None)
            jobs[job_id] = job
            return job

    monkeypatch.setattr(refresh, "warehouse_query", lambda *args: [SimpleNamespace(n=len(jobs))])
    inputs = (Warehouse(), "us-central1", "example.raw.listings_raw", TODAY.date(),
              [data], refresh.LISTING_SCHEMA, 1, tmp_path)
    first = refresh.load_raw(*inputs)
    assert refresh.load_raw(*inputs) == first
    data.write_text('{"listing_id": 13}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="used different input files"):
        refresh.load_raw(*inputs)
