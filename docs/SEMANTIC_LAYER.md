# Etsy dbt Semantic Layer

The Semantic Layer registers `mart_looker_studio_gtm` with MetricFlow. The existing dbt SQL still owns classification, segment membership, competitor rank, evidence scores, and sourcing decisions. The semantic model exposes consistent aggregations over that mart. It uses the embedded dbt v2 / v1.12+ YAML syntax. [dbt semantic models](https://docs.getdbt.com/docs/build/semantic-models?version=2)

## Grain and metrics

The `etsy_listing_snapshot` entity combines `collection_date` and `listing_id`, with one row per priced listing per collection day. Group by `metric_time__day` to compare snapshots. Product family, product type, style, pattern, material, color family, vessel type, currency, evidence quality and the adjusted decision can be used as dimensions.

| Metric | Definition |
| --- | --- |
| `etsy_distinct_listings` | Distinct priced listing IDs in the requested period. A listing observed on multiple days counts once when dates are rolled up. |
| `etsy_market_segments` | Sum of the dashboard's representative-row flag. A segment observed on multiple days contributes once per day. |
| `etsy_source_segments`, `etsy_test_segments`, `etsy_validate_segments` | The same representative-row rule with the corresponding `recommended_decision` applied. |
| `etsy_avg_evidence_score` | Mean score across representative rows, giving each observed segment and date equal weight. |
| `etsy_shop_metrics_coverage` | Share of listing snapshots with a shop snapshot date. Includes current and historical shop records. Format the result as a percentage. |
| `etsy_avg_usd_listing_price` | Mean USD asking price across listing snapshots. Only USD rows contribute to the average. |

The dashboard query selects the latest collection date **across all currencies**, then keeps USD rows. To reproduce that scope in a metric query, use the same latest date and a USD filter. Segment counts match the flag sums in [dashboard_latest.sql](../looker-studio/dashboard_latest.sql). The representative is chosen across all currencies upstream, so a segment with USD listings whose representative uses another currency will be absent from these USD segment counts. A distinct count of segment keys across all USD listing rows can therefore differ. The upstream evidence scores retain their existing currency behavior.

## Build and query

Run from the repo root using the BigQuery profile and environment from the [quickstart](QUICKSTART.md). The plus selector includes the GTM mart and its ancestors. The daily time spine spans the earliest through latest observed collection date and does not synthesize listing snapshots on days without observations.

```sh
dbt parse --project-dir dbt --profiles-dir dbt
dbt build --project-dir dbt --profiles-dir dbt --select +etsy_time_spine
```

With the dbt platform Semantic Layer configured, run the following from `dbt/`. The example reproduces the USD scope for the September 24, 2026 historical snapshot. For the latest dashboard date, substitute the date returned by `max(collection_date)` on `mart_looker_studio_gtm`. [MetricFlow commands](https://docs.getdbt.com/docs/build/metricflow-commands)

```sh
dbt sl query --profiles-dir . \
  --metrics etsy_distinct_listings,etsy_market_segments,etsy_test_segments,etsy_validate_segments,etsy_shop_metrics_coverage \
  --group-by metric_time__day,etsy_listing_snapshot__product_family \
  --where "metric_time__day = '2026-09-24' and etsy_listing_snapshot__currency = 'USD'"
```

Run `dbt test --project-dir dbt --profiles-dir dbt --select assert_etsy_semantic_snapshot_grain` against an existing BigQuery build to check the listing/date key and one representative per segment key. This layer reports observed listing data and sourcing recommendations. The mart does not expose an inventory balance or a stock writeback workflow.

## Compare with the audited USD snapshot

The regression check runs the current YAML metric expressions and compares six values against the audited September 24, 2026 USD baseline. Run from the repository root with the Python dependencies installed.

```sh
python3 scripts/check_semantic_snapshot.py --source output/exports/gtm-data-2026-09-24.json
python3 scripts/check_semantic_snapshot.py --table PROJECT.DATASET.mart_looker_studio_gtm
```

The first command checks the private export hash and evaluates the expressions locally. The export contains shop sales but omits the shop snapshot date, so the local check uses shop sales presence as a coverage proxy. The second command reads the warehouse and uses the actual shop snapshot date. Both report average evidence score and USD price for reference because the historical baseline has no audited averages.
