with segments as (
    select * from {{ ref('mart_market_segments') }}
),

components as (
    select
        *,
        least(100,
            50 * safe_divide(ln(1 + coalesce(median_favorites, 0)), ln(501))
            + 50 * safe_divide(ln(1 + coalesce(median_shop_sales_velocity, 0)), ln(5001))
        ) as demand_score,
        least(100,
            60 * safe_divide(ln(1 + listing_count), ln(501))
            + 40 * safe_divide(ln(1 + shop_count), ln(201))
        ) as competition_score,
        least(100, coalesce(median_price, 0)) as price_power_score
    from segments
)

select
    *,
    round(
        0.60 * demand_score
        + 0.10 * price_power_score
        + 0.30 * (100 - competition_score),
        1
    ) as market_opportunity_score,
    case
        when 0.60 * demand_score + 0.10 * price_power_score + 0.30 * (100 - competition_score) >= 75 then 'SOURCE_CANDIDATE'
        when 0.60 * demand_score + 0.10 * price_power_score + 0.30 * (100 - competition_score) >= 60 then 'TEST_CANDIDATE'
        when 0.60 * demand_score + 0.10 * price_power_score + 0.30 * (100 - competition_score) >= 45 then 'WATCH'
        else 'AVOID'
    end as market_decision_v1
from components

