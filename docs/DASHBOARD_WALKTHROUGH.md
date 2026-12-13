# Looker Studio dashboard walkthrough

[Project overview](../README.md) · [Case study](../portfolio/etsy-sourcing-case-study.md) · [Results](RESULTS.md)

Both English pages were captured from the live report on **September 24, 2026**, after reconnecting it to the refreshed dbt dataset. Their analytical collection date is **2026-09-24 UTC**, matching the README and export. Screenshots are authentic report captures, not mockups.

## Chinese overview (page 1)

![Chinese overview, September 24 snapshot](images/dashboard/overview-zh-2026-09-24.png)

The first page uses the same latest-date USD source. Its scorecards and leading candidates match the English executive page. The obsolete fixed date was replaced with a latest-source-date description.

## Executive decision

![Executive dashboard, September 24 USD snapshot](images/dashboard/executive-decision-2026-09-24.png)

[Open the source page](https://datastudio.google.com/u/1/reporting/dedfb652-1316-4eaa-8ce3-529b1097f05c/page/p_2lgajk2m7d).

| Verified displayed measure | Value |
|---|---:|
| USD listings | 10,935 |
| USD segments | 1,330 |
| TEST candidates | 13 |
| SOURCE candidates | 0 |
| Shop-metrics coverage | 69.81% |

The scatter plot compares opportunity with evidence, while the candidate table adds demand and observed prices. The top displayed TEST segment is `spoon_rest / talavera / unspecified / ceramic / blue_white`: evidence **80.9**, demand **69.92**, opportunity **62.2**, and displayed median price **$35**. The next two displayed TEST candidates are Talavera ceramic dinnerware sets and floral ceramic planters. These are research leads; displayed prices remain provisional because segment aggregation is not currency-normalized.

The proposed 6–8 week validation plan covers supplier quotes, MOQ, landed cost, impressions, conversion, margin, breakage, and returns. It is a future plan, not a completed experiment.

The table's 92 displayed groups reconcile to 94 USD TEST/VALIDATE segment keys: its abbreviated label merges keys that differ in product family or vessel type. [Grain reconciliation](RESULTS.md). Scores in grouped rows should not be interpreted as unique full-key records.

## Price versus demand

![Price versus demand, September 24 USD snapshot](images/dashboard/price-vs-demand-2026-09-24.png)

[Open the source page](https://datastudio.google.com/u/1/reporting/dedfb652-1316-4eaa-8ce3-529b1097f05c/page/p_kglheh6n7d).

The horizontal axis shows median price on a compressed symlog scale; the vertical axis shows demand score. Bubble size represents observed listing count, not product sales. Compare similar product types and styles before considering a premium-positioning hypothesis. The single-color legends do not encode decision classes.

## Consistent date, explicit scope

All public result artifacts now use September 24. The full export contains 13,689 listings and 1,648 segments; the USD-filtered dashboard contains 10,935 listings and 1,330 segments. This difference is expected currency scope. The source query selects the latest warehouse date automatically; stored screenshots remain dated artifacts and must be recaptured after a future refresh.

Shop coverage includes historical metrics. Favorites and shop-level sales velocity remain demand proxies, and a USD report filter does not fix upstream currency mixing. These limitations were not removed by the date correction.

## Capture provenance

The screenshots were captured in Looker Studio presentation mode and cropped to the report canvas. Browser chrome and account UI are excluded. No chart marks or values were redrawn. The same embedded source serves 35 report charts; access permissions were unchanged. Static historical reference pages are archival, not evidence for the current snapshot.

[Capture metadata and image hashes](results/dashboard-captures-2026-09-24.json). Live access depends on existing permissions; public access has not been verified.
