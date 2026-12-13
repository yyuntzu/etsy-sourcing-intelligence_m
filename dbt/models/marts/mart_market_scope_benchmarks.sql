with observations as (
    select
        o.collection_date,
        o.listing_id,
        o.market_scope,
        o.query_id,
        l.product_family,
        l.product_type,
        l.price,
        l.currency,
        l.num_favorers,
        l.shop_id,
        l.shop_sales_velocity
    from {{ ref('int_listing_search_observations') }} o
    inner join {{ ref('fct_listing_snapshot') }} l
        using (collection_date, listing_id)
    qualify row_number() over (
        partition by o.collection_date, o.market_scope, o.listing_id
        order by o.search_rank
    ) = 1
)

select
    collection_date,
    product_family,
    product_type,
    market_scope,
    currency,
    count(*) as listing_count,
    count(distinct shop_id) as shop_count,
    count(distinct query_id) as query_count,
    approx_quantiles(price, 100)[offset(50)] as median_price,
    approx_quantiles(num_favorers, 100)[offset(50)] as median_favorites,
    approx_quantiles(shop_sales_velocity, 100)[offset(50)] as median_shop_sales_velocity,
    safe_divide(count(*), count(distinct shop_id)) as listings_per_shop
from observations
where price is not null
group by 1,2,3,4,5

