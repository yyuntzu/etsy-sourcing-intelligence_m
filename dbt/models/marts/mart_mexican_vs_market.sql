with benchmarks as (
    select * from {{ ref('mart_market_scope_benchmarks') }}
),

rolled_up as (
    select
        collection_date,
        product_family,
        product_type,
        currency,
        if(market_scope = 'mexican_direct', 'mexican_direct', 'broader_market') as benchmark_group,
        sum(listing_count) as listing_count,
        sum(shop_count) as shop_count,
        avg(median_price) as median_price,
        avg(median_favorites) as median_favorites,
        avg(median_shop_sales_velocity) as median_shop_sales_velocity
    from benchmarks
    where market_scope in ('mexican_direct', 'category_control', 'aesthetic')
    group by 1,2,3,4,5
)

select
    collection_date,
    product_family,
    product_type,
    currency,
    max(if(benchmark_group = 'mexican_direct', listing_count, null)) as mexican_listing_count,
    max(if(benchmark_group = 'broader_market', listing_count, null)) as broader_listing_count,
    max(if(benchmark_group = 'mexican_direct', shop_count, null)) as mexican_shop_count,
    max(if(benchmark_group = 'broader_market', shop_count, null)) as broader_shop_count,
    max(if(benchmark_group = 'mexican_direct', median_price, null)) as mexican_median_price,
    max(if(benchmark_group = 'broader_market', median_price, null)) as broader_median_price,
    safe_divide(
        max(if(benchmark_group = 'mexican_direct', median_price, null)),
        nullif(max(if(benchmark_group = 'broader_market', median_price, null)), 0)
    ) - 1 as mexican_price_difference_pct,
    max(if(benchmark_group = 'mexican_direct', median_favorites, null)) as mexican_median_favorites,
    max(if(benchmark_group = 'broader_market', median_favorites, null)) as broader_median_favorites,
    safe_divide(
        max(if(benchmark_group = 'mexican_direct', median_favorites, null)),
        nullif(max(if(benchmark_group = 'broader_market', median_favorites, null)), 0)
    ) - 1 as mexican_favorites_difference_pct,
    max(if(benchmark_group = 'mexican_direct', median_shop_sales_velocity, null)) as mexican_shop_velocity,
    max(if(benchmark_group = 'broader_market', median_shop_sales_velocity, null)) as broader_shop_velocity
from rolled_up
group by 1,2,3,4

