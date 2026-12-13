select
    *,
    round(price_p25, 2) as target_retail_low,
    round(price_p75, 2) as target_retail_high,
    round(median_price * 0.25, 2) as screening_target_landed_cost,
    case
        when product_family in ('textile', 'textile_accessory') then 'Validate fiber, weave, dimensions, strap strength, colorfastness, MOQ, and lead time'
        when product_family = 'ceramic_tabletop' then 'Validate food safety, dimensions, packaging, breakage, MOQ, and lead time'
        when product_family = 'candle' then 'Validate vessel consistency, wax/wick compatibility, product safety, packaging, and breakage'
        else 'Validate specifications, quality, MOQ, landed cost, and lead time'
    end as supplier_validation_plan,
    'NOT_STARTED' as supplier_validation_status,
    'Screening assumption only; replace with supplier quotes and required contribution margin' as landed_cost_note
from {{ ref('mart_opportunity_evidence') }}
where recommended_decision in ('SOURCE', 'TEST', 'VALIDATE')
