# Etsy Sourcing Intelligence — Looker Studio

This is a configuration guide. See the [dashboard walkthrough](../docs/DASHBOARD_WALKTHROUGH.md) for authentic captures of two existing English report pages. See [known limitations](../docs/LIMITATIONS.md). Current segment prices may combine currencies upstream; filtering currency in this dashboard does not repair those aggregates. Rebuild comparable price metrics before relying on price-based rankings.

Use the BigQuery table `mart_looker_studio_gtm` as the report's **single data source**. It contains normalized taxonomy, raw opportunity scores, evidence-adjusted decisions, Mexican-versus-market benchmarks, supplier-validation fields, and listing-level competitor details.

## 1. Build the BigQuery mart

From `dbt/`:

```bash
GCP_PROJECT_ID=your-project-id dbt run --profiles-dir . --select +mart_looker_studio_gtm
GCP_PROJECT_ID=your-project-id dbt test --profiles-dir . --select mart_looker_studio_gtm
```

Connect Looker Studio to:

```text
<GCP project>.<dbt target dataset>.mart_looker_studio_gtm
```

## 2. Configure the data source

- Set `collection_date` to **Date**.
- Set IDs and `segment_key` to **Text**.
- Set score, count, price, benchmark, and concentration fields to **Average** by default because the table is listing-grain.
- Set `price_vs_segment_median_pct`, percentile fields, Mexican difference fields, and shop-share fields to **Percent**.
- Set price fields to **Currency** and filter by `currency` before comparing prices.
- Use `COUNT_DISTINCT(segment_key)` for segment counts.
- Filter segment-level charts to `is_segment_representative = true`.

## 3. Report-level controls

| Control | Field | Suggested default |
|---|---|---|
| Date | `collection_date` | Latest snapshot |
| Currency | `currency` | USD |
| Evidence-adjusted decision | `recommended_decision` | SOURCE, TEST, VALIDATE |
| Evidence quality | `evidence_quality` | All |
| Product family | `product_family` | All |
| Product type | `product_type` | All |
| Market scope | `primary_market_scope` | All |
| Style / pattern | `style`, `pattern` | All |
| Material / color | `material`, `color_family` | All |
| Shipping origin | `shipping_from_country` | All |

Enable cross-filtering on ranking and opportunity charts.

When the Etsy shop endpoint is rate-limited, the pipeline uses the most
recent shop snapshot available on or before the listing date. Display
`shop_metrics_collection_date` or filter on `shop_metrics_age_days` when
shop-data freshness matters.

## 4. Page 1 — GTM Overview

### Scorecards

| Card | Metric | Filter |
|---|---|---|
| Source opportunities | `COUNT_DISTINCT(segment_key)` | `recommended_decision = SOURCE` |
| Test opportunities | `COUNT_DISTINCT(segment_key)` | `recommended_decision = TEST` |
| Validate first | `COUNT_DISTINCT(segment_key)` | `recommended_decision = VALIDATE` |
| Segments reviewed | `COUNT_DISTINCT(segment_key)` | None |
| Median opportunity | `MEDIAN(market_opportunity_score)` | Representative rows only |
| Median evidence | `MEDIAN(evidence_score)` | Representative rows only |

### Opportunity map

- Bubble dimension: `segment_key`
- X-axis: `AVG(competition_score)`
- Y-axis: `AVG(demand_score)`
- Bubble size: `AVG(evidence_score)`
- Bubble color: `recommended_decision`
- Tooltip: opportunity, evidence, listing/shop counts, search-market coverage, median price, and taxonomy

The attractive area is high demand and lower competition, but only bubbles with adequate evidence should become sourcing actions.

### Ranked sourcing table

Dimensions: `recommended_decision`, `evidence_quality`, `product_family`, `product_type`, `style`, `pattern`, `material`, `color_family`.

Metrics: `market_opportunity_score`, `evidence_score`, `demand_score`, `competition_score`, `segment_median_price`, `segment_listing_count`, `segment_shop_count`, and `avg_search_markets_per_listing`.

Sort first by the decision order, then evidence score, then opportunity score.

## 5. Page 2 — Mexico vs. Market

Filter to representative rows and one currency.

### Benchmark scorecards

- `AVG(mexican_median_price)` versus `AVG(broader_median_price)`
- `AVG(mexican_price_difference_pct)`
- `AVG(mexican_median_favorites)` versus `AVG(broader_median_favorites)`
- `AVG(mexican_favorites_difference_pct)`
- `AVG(mexican_shop_velocity)` versus `AVG(broader_shop_velocity)`

### Recommended charts

- Grouped bar by `product_type`: Mexican and broader median price.
- Grouped bar by `product_type`: Mexican and broader median favorites.
- Scatter: Mexican price difference versus favorites difference; bubble size = broader listing count.
- Table: product family/type, Mexican and broader listing/shop counts, price difference, favorites difference, and shop velocity.

Title the page **Mexico-positioned vs. broader search markets**. Do not label the differences as a causal “Mexico premium.”

## 6. Page 3 — Competitor Detail

Table fields:

`competitor_rank`, `competitor_position`, `listing_title`, `listing_url`, `shop_name`, `listing_price`, `price_vs_segment_median_pct`, `num_favorers`, `favorite_percentile`, `shop_sales_velocity`, `shop_rating`, `shipping_from_country`, `origin`, `region`, `production_method`, and `observed_market_scopes`.

Set `listing_url` to URL type and sort by `competitor_rank` ascending.

Recommended charts:

- Scatter: listing price versus favorites, sized by shop velocity and colored by competitor position.
- Bar: top shops by shop velocity.
- Histogram: listing price with a segment-median reference line.
- Donut: listing count by competitor position.

## 7. Page 4 — Price & Market Structure

- Price-band combo chart: `segment_price_p25`, `segment_median_price`, and `segment_price_p75` by product type.
- Supply scatter: shop count versus competition score, sized by listing count.
- Concentration table: `top_5_shop_listing_share`, `top_10_shop_listing_share`, `seller_hhi`, and `largest_shop_listing_share`.
- Taxonomy table: product family, product type, origin, region, style, pattern, material, construction, production method, use case, occasion, and vessel type.

## 8. Page 5 — Sourcing Shortlist

Filter `recommended_decision` to SOURCE, TEST, and VALIDATE.

Table fields:

`recommended_decision`, `evidence_quality`, `product_family`, `product_type`, `style`, `pattern`, `material`, `color_family`, `target_retail_low`, `target_retail_high`, `screening_target_landed_cost`, `supplier_validation_plan`, and `supplier_validation_status`.

The landed-cost field is a screening assumption equal to 25% of segment median price. It must be replaced with supplier quotes and a required contribution-margin model before inventory approval.

## Position definitions

| Position | Meaning |
|---|---|
| `PROVEN_PREMIUM` | Top-quartile favorites and price at/above segment median |
| `DEMAND_LEADER` | Top-quartile favorites without premium pricing |
| `PREMIUM_LOW_PROOF` | Price at least 25% above median without top-quartile favorites |
| `LOW_END_WEAK` | Bottom-quartile favorites and price at least 25% below median |
| `MARKET_MIDDLE` | No strong relative position yet |

## Decision caveat

Favorites and shop sales velocity are observable demand proxies, not listing-level unit sales. Search-market differences are descriptive, not causal. Validate landed cost, MOQ, breakage, lead time, product safety, conversion, and contribution margin before buying inventory.
