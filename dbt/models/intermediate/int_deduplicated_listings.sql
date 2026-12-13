with canonical as (
    select *
    from {{ ref('int_listing_classification') }}
    qualify row_number() over (
        partition by collection_date, listing_id
        order by search_rank, collection_timestamp desc
    ) = 1
),

observation_summary as (
    select
        collection_date,
        listing_id,
        count(*) as search_market_count,
        count(distinct market_scope) as market_scope_count,
        array_agg(distinct query_id ignore nulls) as observed_query_ids,
        array_agg(distinct market_scope ignore nulls) as observed_market_scopes,
        logical_or(market_scope = 'mexican_direct') as observed_in_mexican_direct,
        logical_or(market_scope in ('category_control', 'aesthetic')) as observed_in_broader_market,
        array_agg(market_scope ignore nulls order by search_rank limit 1)[safe_offset(0)] as primary_market_scope
    from {{ ref('int_listing_search_observations') }}
    group by 1, 2
)

select
    c.* except (query_id, query_group, search_product_family, market_scope, keywords, search_rank),
    o.search_market_count,
    o.market_scope_count,
    o.observed_query_ids,
    o.observed_market_scopes,
    o.observed_in_mexican_direct,
    o.observed_in_broader_market,
    o.primary_market_scope
from canonical c
left join observation_summary o using (collection_date, listing_id)

