# Etsy Sourcing Intelligence — Current Analysis Report

**Collection date: September 24, 2026 (UTC)**\
**Report updated: September 24, 2026**\
**Scope: product screening, supplier validation, and small-batch testing**

[README](../README.md) · [Verified results](RESULTS.md) · [Dashboard walkthrough](DASHBOARD_WALKTHROUGH.md)

## Executive conclusion

The refreshed evidence supports supplier research and controlled testing. The all-currency output contains **13 TEST and 90 VALIDATE segments**, with **0 SOURCE**. It does not justify a scaled inventory purchase. The strongest displayed candidates by evidence include blue-and-white Talavera ceramic spoon rests, Talavera dinnerware sets, and floral ceramic planters.

All current README figures, this report, the case study, and the first three live dashboard pages draw on the same September 24 warehouse snapshot. The former mismatch between the repository export and a stale dashboard dataset is resolved. The USD dashboard subset is deliberately smaller than the full export.

## Research scope and pipeline

The current configuration contains **59 searches** across tote bags, spoon rests, pottery, and Ceramica Servin. Collection returned **15,944 observations** and **13,689 unique listings** from **6,534 shops**. Search observations retain context; deduplication prevents one listing appearing in several searches from inflating listing counts.

```mermaid
flowchart LR
    A[59 configured Etsy searches] --> B[15,944 observations]
    B --> C[BigQuery raw snapshots]
    C --> D[dbt: 13,689 unique listings]
    D --> E[1,648 scored segments]
    E --> F[Latest export and README]
    E --> G[Looker Studio: latest date + USD]
```

BigQuery raw loading and the dbt build completed successfully: **15 models and 18 tests passed**. The collection partition is 2026-09-24 UTC; completion at 02:47 UTC was September 23, 21:47 in Chicago. This timezone difference is not a separate data snapshot.

## Results by scope

| Metric | All-currency export | USD dashboard |
|---|---:|---:|
| Unique listings | 13,689 | 10,935 |
| Segments | 1,648 | 1,330 |
| SOURCE | 0 | 0 |
| TEST | 13 | 13 |
| VALIDATE | 90 | 81 |
| WATCH | 888 | 714 |
| AVOID | 657 | 522 |

![Verified September 24 results](images/snapshot-2026-09-24.svg)

Decision labels are heuristic screening outputs. Favorites and shop-level sales velocity do not measure listing-level sales. Differences from earlier snapshots are not interpreted as market growth because search configuration, coverage, and model execution can differ.

## Current candidate examples

The following rows match the first five displayed candidates on the English executive page, sorted by evidence. Prices are observed segment statistics, not retail recommendations or verified landed margins.

| Segment label | Decision | Evidence | Demand | Opportunity | Displayed median price ($) |
|---|---|---:|---:|---:|---:|
| spoon_rest / talavera / unspecified / ceramic / blue_white | TEST | 80.9 | 69.92 | 62.2 | 35 |
| dinnerware_set / talavera / unspecified / ceramic / other_or_unknown | TEST | 79.0 | 63.41 | 61.5 | 194.99 |
| planter / talavera / floral / ceramic / neutral | TEST | 78.4 | 61.48 | 61.7 | 119.8 |
| spoon_rest / talavera / floral / ceramic / neutral | TEST | 74.3 | 67.18 | 60.8 | 35 |
| planter / talavera / geometric / ceramic / multicolor | TEST | 71.0 | 69.56 | 62.2 | 40.99 |

The candidate table displays 92 groups for 94 USD TEST/VALIDATE segment keys because its abbreviated label omits product family and vessel type. This grouping is separate from the resolved date mismatch. Use full keys for unique segment analysis.

## Dashboard pages 1–3

1. **01｜主管決策總覽:** Chinese overview; refreshed scorecards and candidate table, with the obsolete fixed date removed.
2. **Executive Decision Dashboard | EN:** English decision view; current KPI values, opportunity/evidence plot, and evidence-ranked candidate table.
3. **Price vs Demand | EN:** same snapshot and USD scope; median price versus demand with listing count as bubble size.

![Verified Chinese overview](images/dashboard/overview-zh-2026-09-24.png)

![Latest English executive dashboard](images/dashboard/executive-decision-2026-09-24.png)

![Latest price versus demand dashboard](images/dashboard/price-vs-demand-2026-09-24.png)

The embedded source now reads the pipeline's `eccomerce_analyst.mart_looker_studio_gtm` table with a latest-date filter. Existing report permissions were preserved.

## Remaining data limitations

The daily Etsy request budget allowed fresh records for **2,169 shops**. Across all listings, **9,150** have current shop metrics, **222** have historical metrics, and **4,317** have none. The USD dashboard's **69.81%** coverage includes both fresh and historical records. It must not be described as 69.81% same-day shop freshness.

Upstream segment price aggregation still mixes currencies. Filtering the dashboard to USD listings does not normalize that aggregation. Consequently price-sensitive rankings, margins, and premium-positioning hypotheses remain provisional. This report does not claim that fixing dates resolved currency comparability.

## Recommended next actions

Start with supplier quotes and samples for the highest-evidence candidates. Record MOQ, lead time, landed cost, breakage, and product specifications. Resolve currency comparability before setting price-based thresholds. Run a controlled pilot and measure impressions, conversion, returns, and contribution margin before a reorder decision. These are proposed actions, not completed commercial outcomes.

## Verification and publication

The public summary includes a source-file hash. The owner can check dates, uniqueness, decision totals, currency counts, and source consistency with:

```bash
python3 scripts/verify_snapshot.py --source output/exports/gtm-data-2026-09-24.json
```

[Validation record](VALIDATION.md). Raw payloads, credentials, and listing-level exports remain local. Earlier dated reports are historical archives and are superseded for current analysis by this report.
