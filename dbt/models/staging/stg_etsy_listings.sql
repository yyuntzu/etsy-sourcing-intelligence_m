with s as (select * from {{ source('etsy_raw','listings_raw') }})
select collection_timestamp,collection_date,query_id,query_group,
coalesce(product_family,
  case when starts_with(query_id,'tote_') then 'textile_accessory'
       when starts_with(query_id,'runner_') then 'table_runner'
       when starts_with(query_id,'candle_') then 'candle'
       else 'ceramic_tabletop' end) search_product_family,
coalesce(market_scope,
  case when regexp_contains(lower(keywords),r'\b(mexican|mexico|talavera|oaxaca|oaxacan)\b') then 'mexican_direct'
       else 'category_control' end) market_scope,
keywords,search_rank,listing_id,shop_id,
json_value(raw_json,'$.title') title,json_value(raw_json,'$.description') description,json_value(raw_json,'$.url') url,
json_value(raw_json,'$.state') listing_state,safe_cast(json_value(raw_json,'$.creation_timestamp') as int64) creation_timestamp_epoch,
safe_cast(json_value(raw_json,'$.num_favorers') as int64) num_favorers,
safe_cast(json_value(raw_json,'$.price.amount') as numeric)/nullif(safe_cast(json_value(raw_json,'$.price.divisor') as numeric),0) price,
json_value(raw_json,'$.price.currency_code') currency,json_query_array(raw_json,'$.tags') tags_json,json_query_array(raw_json,'$.materials') materials_json,
json_value(raw_json,'$.who_made') who_made,json_value(raw_json,'$.when_made') when_made,raw_json
from s
