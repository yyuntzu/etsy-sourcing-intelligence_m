# Etsy Sourcing Intelligence

## Turning marketplace signals into a sourcing research shortlist

**Focus:** analytics engineering, marketplace analysis, and sourcing decision support\
**Stack:** Python, Etsy Open API, BigQuery, dbt, Looker Studio\
**Stage:** MVP with verified September and December snapshots. Supplier and pilot validation are pending.

[Repository overview](../README.md) · [Technical methodology](../docs/METHODOLOGY.md) · [December results](../docs/DECEMBER_SNAPSHOT.md) · [September baseline](../docs/RESULTS.md)

## The problem

Choosing products to source in Mexico for U.S. Etsy buyers requires more than finding attractive products or searching for “Mexican” keywords. A handwoven table runner can compete on material, style, pattern, and use case, even when shoppers do not search for its country of origin.

The project asks: **which product segments have enough observable market interest and supporting evidence to justify supplier research or a small test?**

## Project scope

The work spans search-market configuration, API collection, warehouse modeling, opportunity scoring, and dashboard-ready outputs. This case study describes the project's capabilities without asserting a specific individual contribution, team size, or employment context. Those details should be confirmed by the owner before the page is published as a personal work history.

## The approach

### 1. Treat searches as observations

A single listing may appear in “Mexican table runner,” “geometric table runner,” and “handwoven table runner.” Counting each appearance as a different product would overstate the market. The pipeline retains search context while constructing a deduplicated listing layer.

### 2. Build reusable analytical layers

Python collects API responses into date-partitioned files and loads BigQuery. dbt separates raw-field cleanup, product classification, market aggregation, and decision logic. The final mart connects segment recommendations with competitor-level context for dashboard drill-down.

### 3. Separate attractiveness from confidence

The opportunity score combines demand proxies, price power, and competition advantage. A second evidence score incorporates listing count, distinct shop count, search coverage, snapshot count, and historical score stability. The model uses both scores to assign a sourcing label.

### 4. Connect recommendations to action

The intended next actions are supplier validation, controlled testing, monitoring, or rejection. A favorable label does not replace landed-cost analysis or a real market test.

## Latest findings — December 12, 2026 (UTC)

![December 12 Looker Studio overview showing the all-currency BigQuery snapshot](../docs/images/dashboard/december-overview-2026-12-12.png)

The U.S. buyer search configuration collected **15,944 observations across 59 searches**. After deduplication, the all-currency BigQuery snapshot contained **13,683 listings** across **1,725 product segments**. It identified **13 TEST**, **99 VALIDATE**, and **0 SOURCE** segments. [December snapshot and candidate details](../docs/DECEMBER_SNAPSHOT.md)

### Executive Decision and Price vs Demand · USD

![December 12 Executive Decision dashboard showing USD scorecards and ranked candidates](../docs/images/dashboard/executive-decision-2026-12-12.png)

The USD dashboard showed **10,882 listings**, **1,385 segments**, **11 TEST**, **84 VALIDATE**, and **0 SOURCE**. Shop metrics covered **84.10%** of USD listings, with **62.5%** carrying shop data from the same collection date.

Talavera ceramic dinnerware sets led the USD TEST shortlist by evidence (**82.6**, opportunity **61.2**, **34 listings**). Blue-and-white Talavera spoon rests scored **80.9** on evidence and **63.1** on opportunity across **13 listings**. The shortlist helps prioritize supplier quotes, samples, and a controlled pilot.

![December 12 Price vs Demand dashboard comparing demand scores and displayed median prices](../docs/images/dashboard/price-vs-demand-2026-12-12.png)

The pricing page compares demand signals with displayed segment median prices. Bubble size represents observed listing count. Currency mixing can affect the upstream median, so price comparisons require currency normalization. The saved captures show the December snapshot. The live USD pages select the latest published warehouse date. [Dashboard walkthrough and capture provenance](../docs/DASHBOARD_WALKTHROUGH.md)

## Verified baseline — September 24, 2026

![September 24 screening output](../docs/images/snapshot-2026-09-24.svg)

The September pipeline completed **59 searches**, collected **15,944 observations**, and produced **13,689 unique listings across 1,648 segments**. The all-currency result was **13 TEST, 90 VALIDATE, 888 WATCH, 657 AVOID, and 0 SOURCE**. The refresh collected current details for 2,169 shops. All 15 dbt models and 18 tests passed.

The September USD dashboard showed **10,935 listings**, **1,330 segments**, **13 TEST**, **0 SOURCE**, and **69.81% shop-metrics coverage**. The blue-and-white Talavera ceramic spoon rest led the displayed TEST candidates by evidence (**80.9**, demand **69.92**, opportunity **62.2**, displayed median price **$35**). The saved captures document the September refresh that aligned the dashboard's data source with the pipeline's dbt mart. [September results and provenance](../docs/RESULTS.md)

<details>
<summary>September 24 Looker Studio captures</summary>

![September 24 Executive Decision dashboard](../docs/images/dashboard/executive-decision-2026-09-24.png)

![September 24 Price vs Demand dashboard](../docs/images/dashboard/price-vs-demand-2026-09-24.png)

</details>

## What the project demonstrates

- Translating a broad commercial question into measurable search markets.
- Designing layered SQL models that separate collection artifacts from analytical entities.
- Making uncertainty visible rather than presenting every high score as a confident decision.
- Connecting aggregate analysis to underlying competitor context.
- Documenting the boundary between an implemented prototype and a validated business outcome.

## Lessons and next steps

The packaging review surfaced two concrete engineering priorities: segment prices currently mix currencies, and same-day local collection can overwrite earlier files. These are documented constraints, not features to hide behind polished results. Addressing them, validating the taxonomy, and connecting supplier economics would make the next iteration more reliable.

The next business milestone is a controlled pilot with actual costs, conversion, and margin measurements. The report link is included in the dashboard supplement with its existing access permissions; a confirmed personal contribution statement remains a publication follow-up.
