with history as (
    select
        *,
        count(*) over (
            partition by product_family, product_type, style, pattern, material, color_family, vessel_type
        ) as snapshot_count,
        stddev_samp(market_opportunity_score) over (
            partition by product_family, product_type, style, pattern, material, color_family, vessel_type
        ) as opportunity_score_stddev
    from {{ ref('mart_sourcing_opportunities') }}
),

scored as (
    select
        *,
        round(
            35 * least(1.0, safe_divide(ln(1 + listing_count), ln(31)))
            + 25 * least(1.0, safe_divide(ln(1 + shop_count), ln(16)))
            + 20 * least(1.0, safe_divide(avg_search_markets_per_listing, 4))
            + 10 * least(1.0, safe_divide(snapshot_count, 4))
            + 10 * greatest(0.0, 1 - safe_divide(coalesce(opportunity_score_stddev, 20), 20)),
            1
        ) as evidence_score
    from history
)

select
    *,
    case
        when evidence_score >= 70 then 'HIGH'
        when evidence_score >= 40 then 'MEDIUM'
        else 'LOW'
    end as evidence_quality,
    case
        when market_opportunity_score < 45 then 'AVOID'
        when market_opportunity_score >= 75 and evidence_score >= 70 then 'SOURCE'
        when market_opportunity_score >= 75 and evidence_score >= 40 then 'TEST'
        when market_opportunity_score >= 75 then 'VALIDATE'
        when market_opportunity_score >= 60 and evidence_score >= 70 then 'TEST'
        when market_opportunity_score >= 60 and evidence_score >= 40 then 'VALIDATE'
        else 'WATCH'
    end as recommended_decision
from scored

