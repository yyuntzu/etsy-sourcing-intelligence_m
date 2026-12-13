with listings as (
    select *
    from {{ ref('fct_listing_snapshot') }}
    where price is not null
),

segments as (
    select *
    from {{ ref('mart_opportunity_evidence') }}
),

enriched as (
    select
        l.*,
        s.listing_count as segment_listing_count,
        s.shop_count as segment_shop_count,
        s.avg_search_markets_per_listing,
        s.top_5_shop_listing_share,
        s.top_10_shop_listing_share,
        s.seller_hhi,
        s.largest_shop_listing_share,
        s.price_p25 as segment_price_p25,
        s.median_price as segment_median_price,
        s.price_p75 as segment_price_p75,
        s.demand_score,
        s.competition_score,
        s.price_power_score,
        s.market_opportunity_score,
        s.market_decision_v1,
        s.evidence_score,
        s.evidence_quality,
        s.recommended_decision,
        safe_divide(l.price, nullif(s.median_price, 0)) - 1 as price_vs_segment_median_pct,
        percent_rank() over (
            partition by l.collection_date, l.product_family, l.product_type, l.style, l.pattern, l.material, l.color_family, l.vessel_type
            order by l.num_favorers
        ) as favorite_percentile,
        percent_rank() over (
            partition by l.collection_date, l.product_family, l.product_type, l.style, l.pattern, l.material, l.color_family, l.vessel_type
            order by l.shop_sales_velocity
        ) as shop_velocity_percentile,
        row_number() over (
            partition by l.collection_date, l.product_family, l.product_type, l.style, l.pattern, l.material, l.color_family, l.vessel_type
            order by l.num_favorers desc, l.shop_sales_velocity desc
        ) as competitor_rank
    from listings l
    left join segments s
        on l.collection_date = s.collection_date
        and l.product_family = s.product_family
        and l.product_type = s.product_type
        and l.style = s.style
        and l.pattern = s.pattern
        and l.material = s.material
        and l.color_family = s.color_family
        and l.vessel_type = s.vessel_type
)

select
    *,
    case
        when favorite_percentile >= 0.75 and price_vs_segment_median_pct >= 0 then 'PROVEN_PREMIUM'
        when favorite_percentile >= 0.75 then 'DEMAND_LEADER'
        when price_vs_segment_median_pct >= 0.25 then 'PREMIUM_LOW_PROOF'
        when favorite_percentile <= 0.25 and price_vs_segment_median_pct <= -0.25 then 'LOW_END_WEAK'
        else 'MARKET_MIDDLE'
    end as competitor_position
from enriched
