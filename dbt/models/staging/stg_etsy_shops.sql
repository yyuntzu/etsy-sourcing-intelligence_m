with s as (select * from {{ source('etsy_raw','shops_raw') }})
select collection_timestamp,collection_date,shop_id,json_value(raw_json,'$.shop_name') shop_name,
safe_cast(coalesce(json_value(raw_json,'$.create_date'),json_value(raw_json,'$.created_timestamp')) as int64) shop_created_epoch,
safe_cast(json_value(raw_json,'$.transaction_sold_count') as int64) shop_sales,
safe_cast(json_value(raw_json,'$.review_count') as int64) shop_review_count,
safe_cast(json_value(raw_json,'$.review_average') as numeric) shop_rating,
json_value(raw_json,'$.shop_location_country_iso') shop_country,json_value(raw_json,'$.shipping_from_country_iso') shipping_from_country,raw_json
from s
