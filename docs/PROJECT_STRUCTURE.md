# Repository map and file inventory

Start with [Setup and execution](QUICKSTART.md) to run the pipeline, [Methodology](METHODOLOGY.md) to read the scoring rules, and [Results and provenance](RESULTS.md) for the public September 24, 2026 snapshot. Run all commands from the repository root.

## Repository layout

| Path | Contents |
|---|---|
| `README.md` | Project overview, architecture, and public snapshot figures |
| `Makefile` | Shortcuts for installing, collecting, loading, transforming, and testing |
| `requirements.txt` | Python package dependencies |
| `.env.example` | Template for Etsy credentials, Google Cloud settings, and the raw-data path |
| `.env` | Local connection settings and credentials |
| `.gitignore` | Exclusion rules for credentials, data, generated files, and reference projects |
| `config/` | Etsy search configuration |
| `src/etsy_sourcing/` | Dataset collection, loading, and local utilities |
| `scripts/` | Report exports, verification, and public packaging |
| `dbt/` | BigQuery sources, transformations, semantic definitions, and tests |
| `looker-studio/` | Looker Studio setup and dashboard SQL |
| `looker/` | Optional LookML model, dashboard, and views |
| `docs/` | Run guide, methodology, validation, diagrams, and public aggregate evidence |
| `portfolio/` | English portfolio case study |
| `tests/` | Local Python test suite |
| `etsy-data/raw/` | Private listing and shop snapshots, partitioned by UTC collection date |
| `output/` | Private exports, reports, workbooks, refresh records, packages, and archives |
| `reference-github/` | Downloaded Instacart ELT, Hadoop/Hive Yelp, and portfolio site examples |
| `tmp/`, `logs/` | Historical report-build workspaces, scratch queries, and legacy runtime logs |
| `.git/`, `.venv/`, `node_modules`, `.pytest_cache/` | Git metadata, local runtimes, and test cache |

## Python and configuration

| Path | Responsibility |
|---|---|
| `config/queries.yaml` | Keywords, search-market labels, pagination, and shop collection settings |
| `src/etsy_sourcing/__init__.py` | Python package marker |
| `src/etsy_sourcing/settings.py` | Loads environment settings and validates Etsy credentials |
| `src/etsy_sourcing/client.py` | Etsy API requests, pagination, retries, and shop lookup |
| `src/etsy_sourcing/collector.py` | Runs configured searches, attaches metadata, and writes dated local snapshots |
| `src/etsy_sourcing/io.py` | Writes one JSON object per line |
| `src/etsy_sourcing/bq_loader.py` | Manages BigQuery raw schemas and appends JSONL data |
| `src/etsy_sourcing/gcs_loader.py` | Copies raw files to Cloud Storage when the optional backup is used |
| `src/etsy_sourcing/sourcing_brief.py` | Standalone unit economics prototype |
| `scripts/export_latest_gtm_data.py` | Exports the latest dashboard mart as JSON with summary, segment, and competitor records |
| `scripts/export_market_segments.py` | Exports the latest evidence-adjusted segment rows as CSV |
| `scripts/verify_snapshot.py` | Checks the public aggregate and optionally reconciles the private JSON export |
| `scripts/check_semantic_snapshot.py` | Compares semantic metric results with the audited September 24 baseline |
| `scripts/build_public_package.py` | Builds an allowlisted distribution folder, ZIP, and SHA-256 manifest |
| `tests/test_sourcing.py` | Tests family inference and the economics helper |

## dbt and dashboard files

| Filename or group | Responsibility |
|---|---|
| `dbt_project.yml`, `profiles.yml.example`, `profiles.yml` | dbt model settings, a sample connection profile, and the private local profile |
| `models/sources.yml` | Declares the BigQuery raw listing and shop tables |
| `stg_etsy_listings.sql`, `stg_etsy_shops.sql` | Extract and type fields from raw API payloads |
| `int_listing_classification.sql`, `int_listing_search_observations.sql` | Tag product attributes and retain listing appearances across search markets |
| `int_deduplicated_listings.sql`, `int_shop_metrics.sql` | Build unique dated listings and dated shop metrics |
| `fct_listing_snapshot.sql` | Joins each listing-day to the latest available shop metrics for that date |
| `mart_market_segments.sql` | Calculates prices, demand indicators, and seller concentration by segment |
| `mart_sourcing_opportunities.sql`, `mart_opportunity_evidence.sql` | Score each segment and apply the evidence-adjusted recommendation rules |
| `mart_market_scope_benchmarks.sql`, `mart_mexican_vs_market.sql` | Build cross-market benchmarks and compare Mexican positioning with broader markets |
| `mart_sourcing_shortlist.sql`, `mart_competitor_listings.sql` | Create the supplier validation shortlist and ranked listing-level competitor details |
| `mart_looker_studio_gtm.sql` | Joins shortlist, competitors, and benchmarks for dashboard use |
| `models/marts/schema.yml` | Column documentation, data tests, and semantic metric definitions |
| `models/semantic/etsy_time_spine.sql`, `models/semantic/schema.yml` | Define the daily time spine and its metadata |
| `tests/assert_etsy_semantic_snapshot_grain.sql` | Checks unique listing-day keys and a single representative per segment |
| `dbt/target/`, `dbt/logs/` | Generated dbt compilation artifacts and local execution logs |
| `looker-studio/dashboard_latest.sql`, `looker-studio/README.md` | Latest USD dashboard query and Looker Studio setup |
| `looker/etsy_sourcing.model.lkml`, `looker/dashboards/etsy_gtm.dashboard.lookml` | Optional LookML model and dashboard definition |
| `looker/views/{competitor_listings,sourcing_opportunities}.view.lkml`, `looker/README.md` | LookML fields and measures for the two dashboard views and their setup |

## Documentation and examples

| Path | Contents |
|---|---|
| `docs/QUICKSTART.md` | Set up and run collection, loading, dbt, and exports |
| `docs/PROJECT_STRUCTURE.md` | Find files and understand their responsibilities |
| `docs/dataflow-guide.html` | Chinese visual walkthrough of the API-to-dashboard data flow |
| `docs/METHODOLOGY.md`, `docs/SEMANTIC_LAYER.md` | Scoring and taxonomy, plus semantic definitions and usage |
| `docs/CURRENT_REPORT.md`, `docs/RESULTS.md` | Published analysis and provenance for the September 24, 2026 baseline |
| `docs/DASHBOARD_WALKTHROUGH.md`, `docs/VALIDATION.md` | Dashboard pages, reconciled measures, and test coverage |
| `docs/LIMITATIONS.md`, `docs/ROADMAP.md` | Analytical constraints and planned work |
| `docs/GITHUB_SETUP.md`, `docs/PACKAGING_NOTES.md` | Publication steps and decisions about package contents |
| `docs/results/` | Dated public aggregate snapshots and records describing dashboard captures |
| `docs/images/`, `docs/images/dashboard/` | Snapshot illustrations and dated dashboard screenshots |
| `portfolio/etsy-sourcing-case-study.md` | Public-facing case study covering the problem, implementation, and findings |

## Local results and archives

| Path | Contents |
|---|---|
| `etsy-data/raw/listings/collection_date=YYYY-MM-DD/<query_id>.jsonl` | One JSONL file per search, with the Etsy response in `raw_json` |
| `etsy-data/raw/shops/collection_date=YYYY-MM-DD/shops.jsonl` | Shop responses collected for the date |
| `output/exports/gtm-data-YYYY-MM-DD.json` | Latest warehouse snapshot exported as summary, segment, and competitor data |
| `output/exports/market-segments-YYYY-MM-DD.csv` | One row per market segment for the exported snapshot |
| `output/reports/` | Historical Markdown reports and related `docx/`, `pdf/`, `pptx/`, and `images/` |
| `output/workbooks/` | Date-labeled Excel projects, source data, and previews |
| `output/refresh-runs/2026-09-24/` | Historical refresh narrative, query backups, logs, raw load batches, checks, and saved one-off scripts |
| `output/packages/` | Versioned publication folders and corresponding ZIPs |
| `output/github-publication/` | Separate checkout prepared for publication |
| `output/local-archive/` | Older exports, legacy scripts and skills, previous documentation, and presentation assets |

The December 12, 2026 run is available locally at `output/exports/market-segments-2026-12-12.csv` and `output/exports/gtm-data-2026-12-12.json`. The saved September run scripts and legacy report workspaces preserve their original execution context and paths. Use the [current quickstart](QUICKSTART.md) for a new run.

Use lowercase English words separated by hyphens for report and export filenames. Append the snapshot date as `YYYY-MM-DD` and a language code where language distinguishes two versions. Python modules and dbt model identifiers use underscores. Existing UTC partition names use `collection_date=YYYY-MM-DD`.
