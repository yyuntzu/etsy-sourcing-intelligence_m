with listings as (
    select * from {{ ref('int_deduplicated_listings') }}
),

listings_with_shop as (
    select
        l.*,
        s.collection_date as shop_metrics_collection_date,
        s.shop_name,
        s.shop_sales,
        s.shop_review_count,
        s.shop_rating,
        s.shop_country,
        s.shipping_from_country,
        s.shop_age_years,
        s.shop_sales_velocity
    from listings l
    left join {{ ref('int_shop_metrics') }} s
        on l.shop_id = s.shop_id
        and s.collection_date <= l.collection_date
    qualify row_number() over (
        partition by l.collection_date, l.listing_id
        order by s.collection_date desc
    ) = 1
)

select
    collection_timestamp,
    collection_date,
    listing_id,
    shop_id,
    title,
    url,
    price,
    currency,
    num_favorers,
    product_family,
    product_type,
    origin,
    region,
    style,
    pattern,
    material,
    construction,
    color_family,
    production_method,
    use_case,
    occasion,
    vessel_type,
    handmade_signal,
    made_in_mexico_signal,
    search_market_count,
    market_scope_count,
    observed_query_ids,
    observed_market_scopes,
    observed_in_mexican_direct,
    observed_in_broader_market,
    primary_market_scope,
    safe_divide(
        date_diff(collection_date, date(timestamp_seconds(creation_timestamp_epoch)), day),
        365.25
    ) as listing_age_years,
    shop_metrics_collection_date,
    date_diff(collection_date, shop_metrics_collection_date, day) as shop_metrics_age_days,
    shop_name,
    shop_sales,
    shop_review_count,
    shop_rating,
    shop_country,
    shipping_from_country,
    shop_age_years,
    shop_sales_velocity
from listings_with_shop

