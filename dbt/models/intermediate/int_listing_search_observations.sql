select
    collection_timestamp,
    collection_date,
    listing_id,
    shop_id,
    query_id,
    query_group,
    search_product_family,
    market_scope,
    keywords,
    search_rank
from {{ ref('stg_etsy_listings') }}
qualify row_number() over (
    partition by collection_date, listing_id, query_id
    order by collection_timestamp desc, search_rank
) = 1

