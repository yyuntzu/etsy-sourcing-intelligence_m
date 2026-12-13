view: sourcing_opportunities {
  sql_table_name: `YOUR_GCP_PROJECT.YOUR_DBT_DATASET.mart_sourcing_opportunities` ;;

  dimension_group: collection_date {
    type: time
    timeframes: [raw, date, week, month]
    sql: ${TABLE}.collection_date ;;
  }
  dimension: segment_key {
    primary_key: yes
    hidden: yes
    sql: CONCAT(CAST(${TABLE}.collection_date AS STRING), '|', ${TABLE}.product_type, '|', ${TABLE}.style, '|', ${TABLE}.material_normalized, '|', ${TABLE}.color_family) ;;
  }
  dimension: product_type { sql: ${TABLE}.product_type ;; }
  dimension: style { sql: ${TABLE}.style ;; }
  dimension: material_normalized { label: "Material" sql: ${TABLE}.material_normalized ;; }
  dimension: color_family { label: "Color Family" sql: ${TABLE}.color_family ;; }
  dimension: currency { sql: ${TABLE}.currency ;; }
  dimension: market_decision {
    label: "GTM Decision"
    sql: ${TABLE}.market_decision ;;
  }
  dimension: market_opportunity_score {
    label: "Opportunity Score"
    type: number
    value_format_name: decimal_1
    sql: ${TABLE}.market_opportunity_score ;;
  }
  dimension: demand_score { type: number sql: ${TABLE}.demand_score ;; }
  dimension: competition_score { type: number sql: ${TABLE}.competition_score ;; }
  dimension: price_power_score { type: number sql: ${TABLE}.price_power_score ;; }
  dimension: listing_count { type: number sql: ${TABLE}.listing_count ;; }
  dimension: shop_count { type: number sql: ${TABLE}.shop_count ;; }
  dimension: price_p25 { type: number value_format_name: usd sql: ${TABLE}.price_p25 ;; }
  dimension: median_price { type: number value_format_name: usd sql: ${TABLE}.median_price ;; }
  dimension: price_p75 { type: number value_format_name: usd sql: ${TABLE}.price_p75 ;; }
  dimension: median_favorites { type: number sql: ${TABLE}.median_favorites ;; }
  dimension: median_shop_sales_velocity { type: number sql: ${TABLE}.median_shop_sales_velocity ;; }
  dimension: avg_shop_rating { type: number value_format: "0.00" sql: ${TABLE}.avg_shop_rating ;; }

  measure: segment_count { type: count }
  measure: average_opportunity_score { type: average sql: ${market_opportunity_score} ;; value_format: "0.0" }
  measure: source_candidate_count {
    type: count
    filters: [market_decision: "SOURCE_CANDIDATE"]
  }
  measure: test_candidate_count {
    type: count
    filters: [market_decision: "TEST_CANDIDATE"]
  }
}
