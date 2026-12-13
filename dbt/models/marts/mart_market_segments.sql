with base as (
    select *
    from {{ ref('fct_listing_snapshot') }}
    where price is not null
),

segment_metrics as (
    select
        collection_date,
        product_family,
        product_type,
        style,
        pattern,
        material,
        color_family,
        vessel_type,
        count(*) as listing_count,
        count(distinct shop_id) as shop_count,
        avg(search_market_count) as avg_search_markets_per_listing,
        countif(observed_in_mexican_direct) as mexican_observed_listing_count,
        countif(observed_in_broader_market) as broader_observed_listing_count,
        approx_quantiles(price, 100)[offset(25)] as price_p25,
        approx_quantiles(price, 100)[offset(50)] as median_price,
        approx_quantiles(price, 100)[offset(75)] as price_p75,
        approx_quantiles(num_favorers, 100)[offset(50)] as median_favorites,
        approx_quantiles(shop_sales_velocity, 100)[offset(50)] as median_shop_sales_velocity,
        avg(shop_rating) as avg_shop_rating
    from base
    group by 1,2,3,4,5,6,7,8
),

shop_counts as (
    select
        collection_date,
        product_family,
        product_type,
        style,
        pattern,
        material,
        color_family,
        vessel_type,
        shop_id,
        count(*) as shop_listing_count
    from base
    where shop_id is not null
    group by 1,2,3,4,5,6,7,8,9
),

shop_shares as (
    select
        *,
        safe_divide(
            shop_listing_count,
            sum(shop_listing_count) over (
                partition by collection_date, product_family, product_type, style, pattern, material, color_family, vessel_type
            )
        ) as shop_listing_share,
        row_number() over (
            partition by collection_date, product_family, product_type, style, pattern, material, color_family, vessel_type
            order by shop_listing_count desc, shop_id
        ) as shop_rank
    from shop_counts
),

concentration as (
    select
        collection_date,
        product_family,
        product_type,
        style,
        pattern,
        material,
        color_family,
        vessel_type,
        sum(if(shop_rank <= 5, shop_listing_share, 0)) as top_5_shop_listing_share,
        sum(if(shop_rank <= 10, shop_listing_share, 0)) as top_10_shop_listing_share,
        sum(pow(shop_listing_share, 2)) as seller_hhi,
        max(shop_listing_share) as largest_shop_listing_share
    from shop_shares
    group by 1,2,3,4,5,6,7,8
)

select
    m.*,
    c.top_5_shop_listing_share,
    c.top_10_shop_listing_share,
    c.seller_hhi,
    c.largest_shop_listing_share
from segment_metrics m
left join concentration c
    using (collection_date, product_family, product_type, style, pattern, material, color_family, vessel_type)

