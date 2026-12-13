view: competitor_listings {
  sql_table_name: `YOUR_GCP_PROJECT.YOUR_DBT_DATASET.mart_competitor_listings` ;;

  dimension: snapshot_listing_key {
    primary_key: yes
    hidden: yes
    sql: CONCAT(CAST(${TABLE}.collection_date AS STRING), '|', CAST(${TABLE}.listing_id AS STRING)) ;;
  }
  dimension_group: collection_date { type: time timeframes: [raw, date, week, month] sql: ${TABLE}.collection_date ;; }
  dimension: listing_id { type: string sql: CAST(${TABLE}.listing_id AS STRING) ;; }
  dimension: listing_url {
    label: "Listing"
    type: string
    sql: ${TABLE}.url ;;
    link: { label: "Open Etsy listing" url: "{{ value }}" }
  }
  dimension: title { sql: ${TABLE}.title ;; }
  dimension: shop_id { type: string sql: CAST(${TABLE}.shop_id AS STRING) ;; }
  dimension: shop_name { sql: ${TABLE}.shop_name ;; }
  dimension: shop_country { sql: ${TABLE}.shop_country ;; }
  dimension: shipping_from_country { sql: ${TABLE}.shipping_from_country ;; }
  dimension: product_type { sql: ${TABLE}.product_type ;; }
  dimension: style { sql: ${TABLE}.style ;; }
  dimension: material_normalized { label: "Material" sql: ${TABLE}.material_normalized ;; }
  dimension: color_family { label: "Color Family" sql: ${TABLE}.color_family ;; }
  dimension: market_decision { label: "GTM Decision" sql: ${TABLE}.market_decision ;; }
  dimension: competitor_position { sql: ${TABLE}.competitor_position ;; }
  dimension: competitor_rank { type: number sql: ${TABLE}.competitor_rank ;; }
  dimension: price { type: number value_format_name: usd sql: ${TABLE}.price ;; }
  dimension: segment_median_price { type: number value_format_name: usd sql: ${TABLE}.segment_median_price ;; }
  dimension: price_vs_segment_median_pct { type: number value_format_name: percent_1 sql: ${TABLE}.price_vs_segment_median_pct ;; }
  dimension: num_favorers { type: number sql: ${TABLE}.num_favorers ;; }
  dimension: favorite_percentile { type: number value_format_name: percent_1 sql: ${TABLE}.favorite_percentile ;; }
  dimension: shop_sales { type: number sql: ${TABLE}.shop_sales ;; }
  dimension: shop_sales_velocity { type: number value_format: "0.0" sql: ${TABLE}.shop_sales_velocity ;; }
  dimension: shop_velocity_percentile { type: number value_format_name: percent_1 sql: ${TABLE}.shop_velocity_percentile ;; }
  dimension: shop_rating { type: number value_format: "0.00" sql: ${TABLE}.shop_rating ;; }
  dimension: search_rank { type: number sql: ${TABLE}.search_rank ;; }
  dimension: listing_age_years { type: number value_format: "0.0" sql: ${TABLE}.listing_age_years ;; }
  dimension: handmade_signal { type: yesno sql: ${TABLE}.handmade_signal ;; }
  dimension: made_in_mexico_signal { type: yesno sql: ${TABLE}.made_in_mexico_signal ;; }
  dimension: market_opportunity_score { type: number value_format: "0.0" sql: ${TABLE}.market_opportunity_score ;; }

  measure: listing_count { type: count }
  measure: median_listing_price { type: median sql: ${price} ;; value_format_name: usd }
  measure: average_favorites { type: average sql: ${num_favorers} ;; value_format: "0" }
  measure: average_shop_velocity { type: average sql: ${shop_sales_velocity} ;; value_format: "0.0" }
}
