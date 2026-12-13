# Methodology

[Project overview](../README.md) · [Known limitations](LIMITATIONS.md)

This document describes the screening framework. Current implementation limits take precedence over intended behavior.

## Analytical Framework

### Query ≠ Product Segment

Search queries are treated as **measurement instruments**, not as
independent product segments.

A single Etsy listing may appear under several searches:

``` text
"Handwoven Modern Mexican Geometric Cotton Table Runner"

→ mexican table runner
→ modern table runner
→ geometric table runner
→ handwoven table runner
→ modern mexican table runner
```

Counting each query as a separate market would overstate market size and
distort competition.

The intended analytical structure is:

``` text
SEARCH QUERY
     ↓
SEARCH OBSERVATION
     ↓
DEDUPLICATED LISTING
     ↓
NORMALIZED PRODUCT ATTRIBUTES
     ↓
PRODUCT SEGMENT
     ↓
MARKET OPPORTUNITY
     ↓
SOURCING DECISION
```

## Search-Market Architecture

Queries are organized by both **what attribute they test** and **what
role they play in the GTM analysis**.

### `query_group`

Describes the product dimension being tested.

Examples:

-   `category`
-   `product`
-   `origin`
-   `region`
-   `style`
-   `pattern`
-   `material`
-   `construction`
-   `production`
-   `color`
-   `positioning`
-   `occasion`
-   `value_prop`

### `market_scope`

Describes the analytical role of the search.

  ----------------------------------------------------------------------------------------
  Market Scope            Purpose                     Example
  ----------------------- --------------------------- ------------------------------------
  `mexican_direct`        Measure direct              `mexican table runner`
                          Mexican/Mexico-positioned
                          competition

  `category_control`      Establish the broader       `table runner`
                          product benchmark

  `aesthetic`             Measure the consumer        `modern geometric table runner`
                          aesthetic market

  `adjacent`              Identify substitutes        `moroccan ceramic candle`
                          competing for the same
                          customer budget

  `purchase_intent`       Measure gifting or          `ceramic candle housewarming gift`
                          occasion-driven positioning
  ----------------------------------------------------------------------------------------

Example configuration:

``` yaml
queries:
  - query_id: runner_mexican_generic
    product_family: table_runner
    query_group: origin
    market_scope: mexican_direct
    keywords: "mexican table runner"

  - query_id: runner_geometric
    product_family: table_runner
    query_group: style
    market_scope: category_control
    keywords: "geometric table runner"

  - query_id: runner_modern_geometric
    product_family: table_runner
    query_group: style
    market_scope: aesthetic
    keywords: "modern geometric table runner"

  - query_id: runner_southwestern
    product_family: table_runner
    query_group: style
    market_scope: adjacent
    keywords: "southwestern table runner"
```

## Mexican vs. Broader-Market Benchmarking

Mexican keywords are **not removed**. They are paired with broader
control searches.

For example:

  Mexican-Positioned Query           Control Query
  ---------------------------------- --------------------------
  `mexican table runner`             `table runner`
  `modern mexican table runner`      `modern table runner`
  `mexican geometric table runner`   `geometric table runner`
  `handwoven mexican table runner`   `handwoven table runner`

This allows the project to compare:

-   median price
-   median favorites
-   listing count
-   shop count
-   shop sales velocity
-   seller concentration
-   demand momentum

The resulting comparison should be interpreted as a **Mexican-positioned
market difference**, not a causal estimate of a "Mexico premium."

## Initial Product Hypotheses

### 1. Modern Mexican Tabletop

Potential sourcing direction:

-   handwoven table runners
-   geometric patterns
-   cotton or natural fibers
-   neutral, earth-tone, black/white, or contemporary color palettes
-   Mexican craftsmanship positioned within a broader modern-home
    aesthetic

The hypothesis is that a product can be **made in Mexico without
depending entirely on "Mexican" as the consumer's search term**.

### 2. Talavera and Small Ceramics

Initial categories include:

-   Talavera vases
-   mugs and cups
-   bowls
-   spoon rests
-   serving trays
-   planters
-   other small hand-painted ceramic vessels

These products are evaluated both as direct Mexican craft products and
against broader ceramic/home-decor categories.

### 3. Talavera / Mexican Ceramic Candles

A second hypothesis is to source suitable ceramic vessels in Mexico and
transform them into differentiated candles.

Potential positioning:

> **Mexican craft + functional art + home fragrance + reusable vessel +
> gifting**

The relevant competitive market therefore extends beyond
`talavera candle` to searches such as:

-   `ceramic candle`
-   `pottery candle`
-   `hand painted ceramic candle`
-   `artisan ceramic candle`
-   `reusable ceramic candle`
-   `portuguese ceramic candle`
-   `moroccan ceramic candle`
-   `mediterranean ceramic candle`

This helps distinguish a true market gap from a keyword with little
underlying demand.

## Product Taxonomy

Listings should be normalized independently of the query that discovered
them.

Target attributes include:

``` text
product_family
product_type
origin
region
style
pattern
material
construction
color_family
production_method
use_case
occasion
vessel_type
```

Example:

``` text
Listing:
"Handwoven Oaxaca Black & Cream Geometric Table Runner"

product_family      textile
product_type        table_runner
origin              mexico
region              oaxaca
style               modern
pattern             geometric
material            cotton
construction        woven
production_method   handwoven
color_family        neutral
```

Example ceramic candle:

``` text
Listing:
"Hand Painted Talavera Ceramic Soy Candle"

product_family      candle
product_type        container_candle
origin              mexico
style               talavera
material            ceramic
production_method   hand_painted
vessel_type         reusable_ceramic
```

## Opportunity Score --- V1

``` text
Market Opportunity Score

= 60% × Demand Score
+ 10% × Price Power Score
+ 30% × (100 − Competition Score)
```

  -----------------------------------------------------------------------
  Component               Calculation             Interpretation
  ----------------------- ----------------------- -----------------------
  Demand                  50% median favorites +  Higher observable
                          50% shop sales          interest and seller
                          velocity, log-scaled    velocity are favorable

  Price Power             Segment median price,   Higher accepted price
                          capped at 100           points may provide more
                                                  gross-margin room

  Competition             60% listing count + 40% Lower supply intensity
                          shop count, log-scaled  is favorable
  -----------------------------------------------------------------------

Current decision bands:

       Score V1 Decision
  ---------- --------------------
        ≥ 75 `SOURCE_CANDIDATE`
    60--74.9 `TEST_CANDIDATE`
    45--59.9 `WATCH`
       \< 45 `AVOID`

Scores are screening signals. MOQ, landed cost, lead time, breakage,
conversion, and contribution margin must be validated before inventory
is purchased.

## Competition --- V2 Baseline

Listing count and shop count are useful first-order measures but do not
fully describe competitive structure.

The current market-segment mart also exposes:

``` text
top_5_shop_listing_share
top_10_shop_listing_share
seller_hhi
largest_shop_listing_share
```

For example, 500 listings distributed across 300 shops represent a
different competitive market from 500 listings controlled by 20 shops.

## Product-Specific Sourcing Risk

Different categories should not be treated as economically identical.

### Table Runners

Typical advantages:

-   lightweight
-   low breakage risk
-   easier storage
-   simpler international transport
-   easier small-batch testing

### Ceramics / Talavera

Additional considerations:

-   weight
-   breakage
-   protective packaging
-   higher fulfillment costs
-   inventory storage
-   vessel consistency
-   additional operational and product-safety considerations when
    converted into candles

Two categories with the same marketplace opportunity score can therefore
have very different sourcing attractiveness.

## Evidence-adjusted decisions: implemented rules

The SQL model `dbt/models/marts/mart_opportunity_evidence.sql` evaluates the following rules in order. This is separate from the raw V1 candidate label.

| Opportunity score | Evidence score | Decision |
|---|---|---|
| Below 45 | Any | AVOID |
| At least 75 | At least 70 | SOURCE |
| At least 75 | 40 to below 70 | TEST |
| At least 75 | Below 40 | VALIDATE |
| 60 to below 75 | At least 70 | TEST |
| 60 to below 75 | 40 to below 70 | VALIDATE |
| All remaining combinations | Any | WATCH |

Evidence combines listing count (35 points), shop count (25), mean search coverage (20), snapshot count (10), and score stability (10). Evidence quality is HIGH at 70+, MEDIUM at 40+, and LOW below 40. The score is a heuristic, not a calibrated probability.

## Economics prototype versus dashboard recommendations

`src/etsy_sourcing/sourcing_brief.py` contains a standalone contribution-margin calculator and separate decision thresholds. It is not the source of the dashboard's evidence-adjusted recommendations. Its default fee and damage allowances are illustrative assumptions, not current marketplace rates or observed business costs. Supplier quotes and realized margins have not been integrated into the published snapshot.
