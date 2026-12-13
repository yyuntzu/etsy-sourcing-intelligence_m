# Setup and execution

Run commands from the repository root unless a step says otherwise. The offline summary requires only Python. The full pipeline needs Etsy app credentials, a Google Cloud project with BigQuery enabled, and access to create jobs and write the target datasets. Cloud jobs may incur charges.

## Request a refresh in Codex

Ask for the latest Etsy product information or invoke the `$etsy-market-refresh` project Skill. It uses the command below to reuse today's verified UTC snapshot or run the full refresh. A new refresh needs access to create a working BigQuery dataset in the same region as the configured data and to publish the verified snapshot to the two reporting marts.

```bash
python3 -m scripts.refresh_etsy_market
python3 -m scripts.refresh_etsy_market --existing
```

The second command checks the latest pair of local exports and writes an English executive brief. Use `--date YYYY-MM-DD` with `--existing` to select a local snapshot. Use `--verify-published` to check today's BigQuery results without starting a collection or publishing. The refresh receipt is written under `output/refresh-runs/YYYY-MM-DD/`. Looker Studio page verification is recorded separately from the BigQuery checks.

## 1. Inspect the included result without credentials

```bash
python3 scripts/verify_snapshot.py
python3 scripts/verify_snapshot.py --date 2026-12-12
```

These commands verify the September baseline and the December aggregate. The full source datasets are private.

## 2. Create a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Fill in your own Etsy credentials and `GCP_PROJECT_ID` in `.env`. Retain `RAW_DATA_DIR=etsy-data/raw` to match the commands below. The Python settings loader reads `.env`; the standalone export scripts and dbt read shell environment variables instead. Export the project and dataset values explicitly:

```bash
export GCP_PROJECT_ID=your-gcp-project-id
export BQ_RAW_DATASET=etsy_raw
export BQ_ANALYTICS_DATASET=etsy_analytics
```

Use an appropriate supported Python environment for your chosen dbt adapter. dbt is a separate tool, not included in the base `requirements.txt`; install `dbt-bigquery` in a compatible environment or use an existing BigQuery-capable dbt installation. No exact dbt dependency lock is asserted by this package.

## 3. Run local tests

```bash
python3 -m pytest -q tests
```

These tests cover the economics helper and product-family inference. They do not validate the complete API, warehouse, or dashboard workflow.

## 4. Collect a snapshot

Review `config/queries.yaml` first; it defines the search coverage and request volume. A limited collection is available for initial setup:

```bash
python3 -m src.etsy_sourcing.collector --config config/queries.yaml --query-prefix spoon_talavera --skip-shop-details
```

To collect the full configured scope, including shop details:

```bash
python3 -m src.etsy_sourcing.collector --config config/queries.yaml
```

Files are written under `etsy-data/raw/listings/collection_date=YYYY-MM-DD/` and the corresponding `shops/` partition. **A same-day rerun can overwrite files.** Preserve a separate copy if you need to retain an earlier run. Logs may report partial failures; successful process completion alone is not proof of complete coverage.

## 5. Authenticate and load BigQuery

Install and configure the Google Cloud CLI, then authenticate using your own account:

```bash
gcloud auth application-default login
python3 -m src.etsy_sourcing.bq_loader --local-dir etsy-data/raw --collection-date YYYY-MM-DD
```

Replace `YYYY-MM-DD` with the date actually collected. Inspect the destination tables before repeating loads. Optional Cloud Storage copying is available through `src.etsy_sourcing.gcs_loader`; it is not required for the direct local-to-BigQuery path.

## 6. Configure and run dbt

```bash
cp dbt/profiles.yml.example dbt/profiles.yml
```

The example profile reads `GCP_PROJECT_ID` and `BQ_ANALYTICS_DATASET` from the shell. Set its location to match your datasets if they are outside the default `US` region.

```bash
cd dbt
dbt debug --profiles-dir .
dbt run --profiles-dir . --select +mart_looker_studio_gtm
dbt test --profiles-dir .
cd ..
```

The `+` selector includes upstream dependencies. Review [known limitations](LIMITATIONS.md), especially currency handling, before using the scores for decisions.

## 7. Export or visualize

```bash
python3 scripts/export_latest_gtm_data.py
python3 scripts/export_market_segments.py
```

Exports are private working data under `output/exports/`. The filenames are `gtm-data-YYYY-MM-DD.json` and `market-segments-YYYY-MM-DD.csv`, where the date comes from the warehouse snapshot. Use `--output` to choose another path. Build the dashboard using [Looker Studio configuration](../looker-studio/README.md) and follow its guidance on representative rows and distinct listing counts.

## 8. Create a clean distribution

```bash
python3 scripts/build_public_package.py
```

This creates a new versioned folder and ZIP beneath ignored `output/packages/`, with a SHA-256 manifest. It uses an explicit file allowlist. It neither commits nor pushes to GitHub.
