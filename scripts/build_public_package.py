"""Build a reviewable source folder and ZIP from an explicit public-file allowlist."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = ('.agents/skills/etsy-market-refresh/SKILL.md',
 '.agents/skills/etsy-market-refresh/references/executive-brief.md',
 '.env.example',
 '.gitignore',
 'Makefile',
 'README.md',
 'config/queries.yaml',
 'dbt/dbt_project.yml',
 'dbt/models/intermediate/int_deduplicated_listings.sql',
 'dbt/models/intermediate/int_listing_classification.sql',
 'dbt/models/intermediate/int_listing_search_observations.sql',
 'dbt/models/intermediate/int_shop_metrics.sql',
 'dbt/models/marts/fct_listing_snapshot.sql',
 'dbt/models/marts/mart_competitor_listings.sql',
 'dbt/models/marts/mart_looker_studio_gtm.sql',
 'dbt/models/marts/mart_market_scope_benchmarks.sql',
 'dbt/models/marts/mart_market_segments.sql',
 'dbt/models/marts/mart_mexican_vs_market.sql',
 'dbt/models/marts/mart_opportunity_evidence.sql',
 'dbt/models/marts/mart_sourcing_opportunities.sql',
 'dbt/models/marts/mart_sourcing_shortlist.sql',
 'dbt/models/marts/schema.yml',
 'dbt/models/semantic/etsy_time_spine.sql',
 'dbt/models/semantic/schema.yml',
 'dbt/models/sources.yml',
 'dbt/models/staging/stg_etsy_listings.sql',
 'dbt/models/staging/stg_etsy_shops.sql',
 'dbt/profiles.yml.example',
 'dbt/tests/assert_etsy_semantic_snapshot_grain.sql',
 'docs/CURRENT_REPORT.md',
 'docs/DASHBOARD_WALKTHROUGH.md',
 'docs/DECEMBER_SNAPSHOT.md',
 'docs/GITHUB_SETUP.md',
 'docs/LIMITATIONS.md',
 'docs/METHODOLOGY.md',
 'docs/PACKAGING_NOTES.md',
 'docs/PROJECT_STRUCTURE.md',
 'docs/QUICKSTART.md',
 'docs/RESULTS.md',
 'docs/ROADMAP.md',
 'docs/SEMANTIC_LAYER.md',
 'docs/VALIDATION.md',
 'docs/dataflow-guide.html',
 'docs/images/dashboard/overview-zh-2026-09-24.png',
 'docs/images/dashboard/executive-decision-2026-09-24.png',
 'docs/images/dashboard/price-vs-demand-2026-09-24.png',
 'docs/images/dashboard/december-overview-2026-12-12.png',
 'docs/images/dashboard/executive-decision-2026-12-12.png',
 'docs/images/dashboard/price-vs-demand-2026-12-12.png',
 'docs/images/snapshot-2026-09-24.svg',
 'docs/results/dashboard-captures-2026-09-24.json',
 'docs/results/dashboard-captures-2026-12-12.json',
 'docs/results/snapshot-2026-09-24.json',
 'docs/results/snapshot-2026-12-12.json',
 'looker-studio/README.md',
 'looker-studio/dashboard_latest.sql',
 'looker/README.md',
 'looker/dashboards/etsy_gtm.dashboard.lookml',
 'looker/etsy_sourcing.model.lkml',
 'looker/views/competitor_listings.view.lkml',
 'looker/views/sourcing_opportunities.view.lkml',
 'portfolio/etsy-sourcing-case-study.md',
 'requirements.txt',
 'scripts/build_public_package.py',
 'scripts/check_semantic_snapshot.py',
 'scripts/export_latest_gtm_data.py',
 'scripts/export_market_segments.py',
 'scripts/refresh_etsy_market.py',
 'scripts/report_etsy_market.py',
 'scripts/verify_snapshot.py',
 'src/etsy_sourcing/__init__.py',
 'src/etsy_sourcing/bq_loader.py',
 'src/etsy_sourcing/client.py',
 'src/etsy_sourcing/collector.py',
 'src/etsy_sourcing/gcs_loader.py',
 'src/etsy_sourcing/io.py',
 'src/etsy_sourcing/settings.py',
 'src/etsy_sourcing/sourcing_brief.py',
 'tests/test_market_refresh.py',
 'tests/test_sourcing.py')


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    name = f"etsy-sourcing-intelligence-{stamp}"
    output = ROOT / "output/packages"
    destination = output / name
    # Validate every input before creating the distribution. Never follow symlinks.
    payloads = {}
    for relative in FILES:
        source = ROOT / relative
        if not source.is_file() or any(p.is_symlink() for p in (source, *source.parents)):
            raise ValueError(f"Missing or symlinked input: {relative}")
        source.resolve().relative_to(ROOT.resolve())
        payloads[relative] = source.read_bytes()
    for relative, payload in payloads.items():
        if not relative.endswith(".md"):
            continue
        for target in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", payload.decode()):
            target = target.split("#", 1)[0]
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            resolved = ((ROOT / relative).parent / target).resolve()
            try:
                packaged_target = resolved.relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                raise ValueError(f"Link outside package: {relative}: {target}") from None
            if packaged_target not in payloads:
                raise ValueError(f"Unpackaged link target: {relative}: {target}")
    destination.mkdir(parents=True, exist_ok=False)
    entries = []
    for relative, payload in payloads.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        entries.append({"path": relative, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
    manifest = {"created_utc": stamp, "file_count_excluding_manifest": len(entries), "files": entries}
    (destination / "PACKAGE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    archive = Path(shutil.make_archive(str(destination), "zip", root_dir=output, base_dir=name))
    with zipfile.ZipFile(archive) as packaged:
        expected = {f"{name}/{entry['path']}" for entry in entries} | {f"{name}/PACKAGE_MANIFEST.json"}
        actual = {entry.filename for entry in packaged.infolist() if not entry.is_dir()}
        if actual != expected or packaged.testzip() is not None:
            raise ValueError("Archive membership or CRC validation failed")
        for entry in entries:
            if hashlib.sha256(packaged.read(f"{name}/{entry['path']}")).hexdigest() != entry['sha256']:
                raise ValueError(f"Archive hash mismatch: {entry['path']}")
    print(json.dumps({"folder": str(destination), "zip": str(archive), "files_including_manifest": len(entries) + 1, "zip_bytes": archive.stat().st_size}, indent=2))


if __name__ == "__main__":
    main()
