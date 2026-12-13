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

## Latest findings — December 12, 2026

The U.S. buyer search configuration returned **13,683 distinct listings**. The dashboard's USD scope contained **10,882 listings** across **1,385 product segments**. It identified **11 TEST**, **84 VALIDATE**, and **0 SOURCE** segments.

Talavera ceramic dinnerware sets led the USD TEST shortlist by evidence score (82.6). Blue-and-white Talavera spoon rests remained on the shortlist, with opportunity **63.1** and evidence **80.9** across **13 listings**. These are leads for supplier quotes, samples, and a controlled pilot. [December snapshot and candidate details](../docs/DECEMBER_SNAPSHOT.md)

## Verified baseline — September 24, 2026

![September 24 screening output](../docs/images/snapshot-2026-09-24.svg)

The refreshed pipeline completed **59 searches**, collected **15,944 observations**, and produced **13,689 unique listings across 1,648 segments**. The all-currency evidence-adjusted result is **13 TEST, 90 VALIDATE, 888 WATCH, 657 AVOID, and 0 SOURCE**. All 15 dbt models and 18 tests passed.

These outputs guide research; they are not evidence of sales or profitability. Fresh shop records cover 2,169 shops, with historical metrics retained where available. Currency normalization remains necessary before relying on price-sensitive rankings.

## Dashboard walkthrough: making the analysis usable

![Updated executive decision dashboard](../docs/images/dashboard/executive-decision-2026-09-24.png)

The saved dashboard capture shows the September 24 USD baseline with **10,935 listings, 1,330 segments, 13 TEST candidates, 0 SOURCE candidates, and 69.81% shop-metrics coverage**.

The highest-evidence displayed TEST segment is a blue-and-white Talavera ceramic spoon rest: evidence **80.9**, demand **69.92**, opportunity **62.2**, and displayed median price **$35**. It is a lead for supplier quotes and controlled testing, not a purchase recommendation. Price comparability remains provisional.

![Updated price versus demand dashboard](../docs/images/dashboard/price-vs-demand-2026-09-24.png)

The pricing page compares demand proxies with segment prices, using observed listing count as bubble size. It supports investigation of comparable markets rather than claiming willingness to pay or unit sales.

The September refresh resolved a reporting defect. The dashboard queried a stale dataset while repository evidence used a newer export. Reconnecting the source to the pipeline's dbt mart aligned the saved September captures and their public summary. The live dashboard now selects the latest published date. [Dashboard walkthrough and provenance](../docs/DASHBOARD_WALKTHROUGH.md)

## What the project demonstrates

- Translating a broad commercial question into measurable search markets.
- Designing layered SQL models that separate collection artifacts from analytical entities.
- Making uncertainty visible rather than presenting every high score as a confident decision.
- Connecting aggregate analysis to underlying competitor context.
- Documenting the boundary between an implemented prototype and a validated business outcome.

## Lessons and next steps

The packaging review surfaced two concrete engineering priorities: segment prices currently mix currencies, and same-day local collection can overwrite earlier files. These are documented constraints, not features to hide behind polished results. Addressing them, validating the taxonomy, and connecting supplier economics would make the next iteration more reliable.

The next business milestone is a controlled pilot with actual costs, conversion, and margin measurements. The report link is included in the dashboard supplement with its existing access permissions; a confirmed personal contribution statement remains a publication follow-up.

---

*Website handoff: this English case study is content for a future portfolio website. The summary illustration is generated from verified aggregate counts; both dashboard screenshots are authentic September 24 captures. Replace relative links when adapting it to another site.*
