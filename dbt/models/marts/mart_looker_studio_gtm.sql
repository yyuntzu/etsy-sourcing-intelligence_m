-- One listing-grain table for Looker Studio. Segment, evidence, taxonomy,
-- benchmark, sourcing, and competitor fields share one filterable source.
with competitors as (
    select * from {{ ref('mart_competitor_listings') }}
),

shortlist as (
    select * from {{ ref('mart_sourcing_shortlist') }}
),

benchmarks as (
    select * from {{ ref('mart_mexican_vs_market') }}
)

select
    c.collection_date,
    concat(
        cast(c.collection_date as string), '|', c.product_family, '|', c.product_type, '|',
        c.style, '|', c.pattern, '|', c.material, '|', c.color_family, '|', c.vessel_type
    ) as segment_key,
    c.product_family,
    c.product_type,
    c.origin,
    c.region,
    c.style,
    c.pattern,
    c.material,
    c.material as material_normalized,
    c.construction,
    c.color_family,
    c.production_method,
    c.use_case,
    c.occasion,
    c.vessel_type,
    c.currency,
    c.market_decision_v1 as market_decision,
    c.recommended_decision,
    c.market_opportunity_score,
    c.evidence_score,
    c.evidence_quality,
    c.demand_score,
    c.competition_score,
    c.price_power_score,
    c.segment_listing_count,
    c.segment_shop_count,
    c.avg_search_markets_per_listing,
    c.top_5_shop_listing_share,
    c.top_10_shop_listing_share,
    c.seller_hhi,
    c.largest_shop_listing_share,
    c.segment_price_p25,
    c.segment_median_price,
    c.segment_price_p75,
    s.target_retail_low,
    s.target_retail_high,
    s.screening_target_landed_cost,
    s.supplier_validation_plan,
    s.supplier_validation_status,
    s.landed_cost_note,
    b.mexican_listing_count,
    b.broader_listing_count,
    b.mexican_shop_count,
    b.broader_shop_count,
    b.mexican_median_price,
    b.broader_median_price,
    b.mexican_price_difference_pct,
    b.mexican_median_favorites,
    b.broader_median_favorites,
    b.mexican_favorites_difference_pct,
    b.mexican_shop_velocity,
    b.broader_shop_velocity,
    c.listing_id,
    c.title as listing_title,
    c.url as listing_url,
    c.competitor_rank,
    c.competitor_rank = 1 as is_segment_representative,
    c.competitor_position,
    c.price as listing_price,
    c.price_vs_segment_median_pct,
    c.num_favorers,
    c.favorite_percentile,
    c.listing_age_years,
    c.handmade_signal,
    c.made_in_mexico_signal,
    c.search_market_count,
    c.market_scope_count,
    c.observed_query_ids,
    c.observed_market_scopes,
    c.observed_in_mexican_direct,
    c.observed_in_broader_market,
    c.primary_market_scope,
    c.shop_id,
    c.shop_metrics_collection_date,
    c.shop_metrics_age_days,
    c.shop_name,
    c.shop_country,
    c.shipping_from_country,
    c.shop_sales,
    c.shop_review_count,
    c.shop_rating,
    c.shop_age_years,
    c.shop_sales_velocity,
    c.shop_velocity_percentile
from competitors c
left join shortlist s
    on c.collection_date = s.collection_date
    and c.product_family = s.product_family
    and c.product_type = s.product_type
    and c.style = s.style
    and c.pattern = s.pattern
    and c.material = s.material
    and c.color_family = s.color_family
    and c.vessel_type = s.vessel_type
left join benchmarks b
    on c.collection_date = b.collection_date
    and c.product_family = b.product_family
    and c.product_type = b.product_type
    and c.currency = b.currency
