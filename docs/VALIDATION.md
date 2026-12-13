# Validation record

Updated September 24, 2026.

## Executed refresh

- All 59 configured searches completed: 15,944 observations and 13,689 distinct listing IDs.
- BigQuery atomic load jobs appended 15,944 listing observations and 2,169 current shop records, preserving previous dates.
- dbt build: **15 models and 18 tests passed**.
- Latest warehouse date, raw count, query coverage, listing uniqueness, segment uniqueness, and export/warehouse agreement passed.
- Private-source SHA-256, record dates, decision counts, currency counts, and summary consistency verified with `scripts/verify_snapshot.py`.
- Both English Looker Studio pages display matching USD KPIs: 10,935 listings, 1,330 segments, 13 TEST, 0 SOURCE, 69.81% coverage.
- The top executive table candidates agree with the warehouse results. Its 92 label groups reconcile to 94 full candidate segment keys.
- Current screenshots were visually inspected; the result illustration and public summary use the same collection date.

## Publication checks

The package builder verifies its file allowlist, local Markdown link targets, archive membership, and SHA-256 manifest. The offline verifier checks current summary consistency without credentials. Earlier local Python tests passed (4 tests); that suite covers only economics and family inference, not the entire pipeline.

## Limits

Only 2,169 shops were refreshed because of the remaining Etsy daily quota. Shop coverage includes historical records. Currency normalization, market representativeness, taxonomy accuracy, supplier economics, public report access, and scheduled operation have not been established by this refresh. No realized commercial outcome is claimed.

## dbt model test reference

The table describes the data tests declared in the current dbt project. The refresh results above refer to the September 24 run. In dbt, a `not_null` failure indicates a missing value. An `accepted_values` failure indicates a non-null value outside the expected list. Check nulls separately when a column only has an accepted-values test.

| Model | Existing tests | What a failure means |
| --- | --- | --- |
| `mart_market_scope_benchmarks` | `collection_date` required. `market_scope` must be one of the seven categories in [schema.yml](../dbt/models/marts/schema.yml). | A benchmark cannot be assigned to a snapshot date, or it uses an unknown search-market category. |
| `mart_mexican_vs_market` | `collection_date` and `product_family` required. | A market comparison is missing its date or product family. |
| `mart_sourcing_opportunities` | `collection_date` and `market_opportunity_score` required. `market_decision_v1` allows `SOURCE_CANDIDATE`, `TEST_CANDIDATE`, `WATCH`, and `AVOID`. | A segment is missing its date or score, or the initial decision uses an unsupported code. |
| `mart_opportunity_evidence` | `evidence_score` required. `evidence_quality` allows `HIGH`, `MEDIUM`, and `LOW`. `recommended_decision` allows `SOURCE`, `TEST`, `VALIDATE`, `WATCH`, and `AVOID`. | A segment is missing its evidence score, or its evidence tier or adjusted decision uses an unsupported code. |
| `mart_sourcing_shortlist` | `recommended_decision` required. `supplier_validation_status` allows `NOT_STARTED`. | A shortlist row is missing its decision, or the supplier workflow status differs from the current placeholder. |
| `mart_competitor_listings` | `listing_id` and `collection_date` required. `competitor_position` must be one of the five labels in [schema.yml](../dbt/models/marts/schema.yml). | A competitor row is missing its listing or snapshot date, or its position uses an unsupported label. |
| `mart_looker_studio_gtm` | `collection_date`, `listing_id`, and `segment_key` required. The [grain test](../dbt/tests/assert_etsy_semantic_snapshot_grain.sql) checks uniqueness of `(collection_date, listing_id)` and exactly one representative per dated segment across all currencies. | A dashboard row is missing a key, a listing appears more than once on the same date, or a segment has zero or multiple representative rows. Duplicates can inflate listing-level averages, and bad representative flags can change segment counts. |

The staging and intermediate models, `fct_listing_snapshot`, `mart_market_segments`, and `etsy_time_spine` currently have no direct data tests declared. The time spine's `granularity: day` config describes the date column to MetricFlow.

Run from the repository root using the configured BigQuery profile. These commands test existing relations.

```sh
dbt test --project-dir dbt --profiles-dir dbt
dbt test --project-dir dbt --profiles-dir dbt --select mart_looker_studio_gtm
dbt test --project-dir dbt --profiles-dir dbt --select assert_etsy_semantic_snapshot_grain
```

For the grain test, `duplicate_listing_snapshot` reports the date and listing ID in `row_key`, and `invalid_segment_representative` reports the segment key. For a comparison against historical dashboard numbers, see the [Semantic Layer regression check](SEMANTIC_LAYER.md#compare-with-the-audited-usd-snapshot).
