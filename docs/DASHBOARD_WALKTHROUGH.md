# Looker Studio dashboard walkthrough

[Project overview](../README.md) · [Portfolio case study](../portfolio/etsy-sourcing-case-study.md) · [December results](DECEMBER_SNAPSHOT.md) · [September baseline](RESULTS.md)

These screenshots show the **December 12, 2026 (UTC)** collection snapshot. The December Overview report shows all currencies. The two English pages show the USD dashboard subset.

## December Overview · All currencies

![December Overview with the all-currency BigQuery totals](images/dashboard/december-overview-2026-12-12.png)

The overview presents a fixed visual summary of the December BigQuery query. Its **Snapshot Data** page queries the same date directly in BigQuery for the underlying totals. [Open December Overview](https://datastudio.google.com/u/1/reporting/2f85a441-ecf6-4172-9412-5b13cd118aaa/page/87UFG) · [Open Snapshot Data](https://datastudio.google.com/u/1/reporting/2f85a441-ecf6-4172-9412-5b13cd118aaa/page/p_b745s9d79d)

| Measure | All currencies | USD dashboard |
|---|---:|---:|
| Unique listings | 13,683 | 10,882 |
| Product segments | 1,725 | 1,385 |
| SOURCE | 0 | 0 |
| TEST | 13 | 11 |
| VALIDATE | 99 | 84 |
| WATCH | 1,009 | 820 |
| AVOID | 604 | 470 |

## Executive Decision · USD

![December Executive Decision page with USD scorecards and the candidate table](images/dashboard/executive-decision-2026-12-12.png)

Both English pages display **10,882 USD listings**, **1,385 USD segments**, **11 TEST**, **0 SOURCE**, and **84.10% shop-metrics coverage**. Coverage includes current and historical shop metrics. **62.5%** of USD listings have shop metrics from the same collection date. [Open Executive Decision](https://datastudio.google.com/u/1/reporting/dedfb652-1316-4eaa-8ce3-529b1097f05c/page/p_2lgajk2m7d)

The scatter plot compares opportunity and evidence. The candidate table adds demand and median asking price. The five leading displayed TEST candidates are ranked by evidence.

| Segment | Evidence | Demand | Opportunity | Displayed median price |
|---|---:|---:|---:|---:|
| Talavera ceramic dinnerware set | 82.6 | 62.93 | 61.2 | $160.00 |
| Blue-and-white Talavera ceramic spoon rest | 80.9 | 70.82 | 63.1 | $35.00 |
| Rustic ceramic mug | 78.9 | 78.10 | 64.4 | $29.99 |
| Neutral floral Talavera ceramic spoon rest | 76.8 | 66.31 | 60.3 | $35.00 |
| Multicolor geometric Talavera ceramic planter | 75.1 | 62.93 | 60.3 | $65.00 |

The candidate table shows **92 display groups** from **95 USD TEST and VALIDATE segment keys**. Its shortened label combines segments that differ in product family or vessel type. Use the full segment key for distinct counts.

The proposed 6–8 week validation plan covers supplier quotes, minimum order quantity, landed cost, a small listing test, and a review of conversion, margin, breakage, and returns.

## Price vs Demand · USD

![December Price vs Demand page showing observed listing counts and demand scores](images/dashboard/price-vs-demand-2026-12-12.png)

The horizontal axis shows the displayed segment median price on a compressed scale. The vertical axis shows the demand score. Bubble size represents observed listing count, and the single-color legend represents product segments. Compare similar products when investigating price positioning. Favorites and shop-level sales velocity are demand proxies. Because segment prices can mix currencies upstream, verify currency-comparable prices before using the chart for sourcing decisions. [Open Price vs Demand](https://datastudio.google.com/u/1/reporting/dedfb652-1316-4eaa-8ce3-529b1097f05c/page/p_kglheh6n7d)

## Capture provenance

The supplied Looker Studio screenshots were captured on **December 13, 2026 (U.S. Central Time)**. The English pages select the latest published BigQuery date, so their live values may change after a later refresh. The saved December images and the separate September captures preserve each dated view. Live report access follows the reports’ sharing settings. [December capture metadata and image hashes](results/dashboard-captures-2026-12-12.json) · [September capture metadata](results/dashboard-captures-2026-09-24.json)
