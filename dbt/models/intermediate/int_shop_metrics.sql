with x as (select * from {{ ref('stg_etsy_shops') }} qualify row_number() over(partition by shop_id,collection_date order by collection_timestamp desc)=1)
select *,greatest(date_diff(collection_date,date(timestamp_seconds(shop_created_epoch)),day)/365.25,.01) shop_age_years,
safe_divide(shop_sales,greatest(date_diff(collection_date,date(timestamp_seconds(shop_created_epoch)),day)/365.25,.01)) shop_sales_velocity
from x
