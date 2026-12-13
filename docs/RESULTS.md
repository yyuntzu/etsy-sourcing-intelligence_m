# Results and provenance

[Project overview](../README.md)

## One collection date: September 24, 2026

The [public aggregate](results/snapshot-2026-09-24.json), README illustration, case study, and Looker Studio captures all describe the **2026-09-24 UTC collection snapshot**. The pipeline completed at 02:47 UTC (September 23, 21:47 America/Chicago); capture time and local calendar time do not change the collection-date partition.

59 configured searches returned 15,944 observations, deduplicated to 13,689 listings. BigQuery received 15,944 raw listing rows and 2,169 shop records. All 15 dbt models and 18 tests passed. The public aggregate records the SHA-256 of the private export `output/exports/gtm-data-2026-09-24.json`; listing-level records are not distributed.

| Scope | Listings | Segments | SOURCE | TEST | VALIDATE | WATCH | AVOID |
|---|---:|---:|---:|---:|---:|---:|---:|
| All currencies | 13,689 | 1,648 | 0 | 13 | 90 | 888 | 657 |
| USD dashboard | 10,935 | 1,330 | 0 | 13 | 81 | 714 | 522 |

USD segment counts use USD representative rows, consistent with the live scorecard. A downstream USD filter does not normalize prices within the upstream segment aggregates.

## Date mismatch resolved

The report previously queried a separate, stale analytics dataset. Its source now reads `eccomerce_analyst.mart_looker_studio_gtm`, the same mart used by the refreshed pipeline, with `MAX(collection_date)` and the existing USD filter. Old result images and date labels have been replaced in the current package. Differences between the two columns above reflect scope, not different collection dates, and are not evidence of market growth.

## Shop freshness and coverage

API request limits allowed 2,169 of 6,534 observed shops to be refreshed, prioritized by distinct-listing coverage. Of the 13,689 listing rows, 9,150 have current shop metrics, 222 use historical metrics, and 4,317 have none. The remaining 4,365 shops were not freshly collected. USD shop-metrics coverage is 69.81%, including historical records. This limitation is separate from the resolved presentation-date mismatch.

## Candidate table reconciliation

The USD export has 94 TEST/VALIDATE segment keys. The dashboard table displays 92 groups because it groups by decision and the five-part display label; that label omits product family and vessel type from the complete segment key. Recomputing those display groups from the export returns 92. Use the 1,330-segment KPI and complete keys for segment counts, rather than counting table labels.

## Recheck the evidence

```bash
python3 scripts/verify_snapshot.py
python3 scripts/verify_snapshot.py --source output/exports/gtm-data-2026-09-24.json
```

The first command checks the included aggregate. The second additionally checks the owner's private source hash, dates, distinct keys, currency counts, and exported summary. These checks do not call cloud services. [Validation record](VALIDATION.md) · [Dashboard captures](DASHBOARD_WALKTHROUGH.md).

Screening labels do not demonstrate realized sales, validated supplier economics, or product profitability. [Known limitations](LIMITATIONS.md).
