- dashboard: etsy_gtm_command_center
  title: "Etsy GTM Command Center"
  layout: newspaper
  preferred_viewer: dashboards-next
  description: "Prioritize product segments and inspect the competitors behind each signal. Favorites and shop sales velocity are demand proxies, not SKU unit sales."
  filters:
  - name: Snapshot Date
    title: Snapshot Date
    type: field_filter
    default_value: "30 days"
    allow_multiple_values: true
    required: false
    ui_config: {type: advanced, display: popover}
    model: etsy_sourcing
    explore: sourcing_opportunities
    field: sourcing_opportunities.collection_date_date
  - name: Product Type
    title: Product Type
    type: field_filter
    allow_multiple_values: true
    required: false
    ui_config: {type: tag_list, display: popover}
    model: etsy_sourcing
    explore: sourcing_opportunities
    field: sourcing_opportunities.product_type
  - name: GTM Decision
    title: GTM Decision
    type: field_filter
    default_value: "SOURCE_CANDIDATE,TEST_CANDIDATE,WATCH"
    allow_multiple_values: true
    required: false
    ui_config: {type: tag_list, display: popover}
    model: etsy_sourcing
    explore: sourcing_opportunities
    field: sourcing_opportunities.market_decision
  - name: Style
    title: Style
    type: field_filter
    allow_multiple_values: true
    required: false
    ui_config: {type: tag_list, display: popover}
    model: etsy_sourcing
    explore: sourcing_opportunities
    field: sourcing_opportunities.style
  - name: Material
    title: Material
    type: field_filter
    allow_multiple_values: true
    required: false
    ui_config: {type: tag_list, display: popover}
    model: etsy_sourcing
    explore: sourcing_opportunities
    field: sourcing_opportunities.material_normalized
  - name: Color Family
    title: Color Family
    type: field_filter
    allow_multiple_values: true
    required: false
    ui_config: {type: tag_list, display: popover}
    model: etsy_sourcing
    explore: sourcing_opportunities
    field: sourcing_opportunities.color_family

  elements:
  - name: source_candidates
    title: Source Candidates
    model: etsy_sourcing
    explore: sourcing_opportunities
    type: single_value
    fields: [sourcing_opportunities.source_candidate_count]
    listen: {Snapshot Date: sourcing_opportunities.collection_date_date, Product Type: sourcing_opportunities.product_type, GTM Decision: sourcing_opportunities.market_decision, Style: sourcing_opportunities.style, Material: sourcing_opportunities.material_normalized, Color Family: sourcing_opportunities.color_family}
    row: 0
    col: 0
    width: 6
    height: 4
  - name: test_candidates
    title: Test Candidates
    model: etsy_sourcing
    explore: sourcing_opportunities
    type: single_value
    fields: [sourcing_opportunities.test_candidate_count]
    listen: {Snapshot Date: sourcing_opportunities.collection_date_date, Product Type: sourcing_opportunities.product_type, GTM Decision: sourcing_opportunities.market_decision, Style: sourcing_opportunities.style, Material: sourcing_opportunities.material_normalized, Color Family: sourcing_opportunities.color_family}
    row: 0
    col: 6
    width: 6
    height: 4
  - name: avg_opportunity
    title: Average Opportunity Score
    model: etsy_sourcing
    explore: sourcing_opportunities
    type: single_value
    fields: [sourcing_opportunities.average_opportunity_score]
    listen: {Snapshot Date: sourcing_opportunities.collection_date_date, Product Type: sourcing_opportunities.product_type, GTM Decision: sourcing_opportunities.market_decision, Style: sourcing_opportunities.style, Material: sourcing_opportunities.material_normalized, Color Family: sourcing_opportunities.color_family}
    row: 0
    col: 12
    width: 6
    height: 4
  - name: segment_count
    title: Segments Reviewed
    model: etsy_sourcing
    explore: sourcing_opportunities
    type: single_value
    fields: [sourcing_opportunities.segment_count]
    listen: {Snapshot Date: sourcing_opportunities.collection_date_date, Product Type: sourcing_opportunities.product_type, GTM Decision: sourcing_opportunities.market_decision, Style: sourcing_opportunities.style, Material: sourcing_opportunities.material_normalized, Color Family: sourcing_opportunities.color_family}
    row: 0
    col: 18
    width: 6
    height: 4
  - name: opportunity_map
    title: "Opportunity Map — Demand vs Competition"
    model: etsy_sourcing
    explore: sourcing_opportunities
    type: looker_scatter
    fields: [sourcing_opportunities.product_type, sourcing_opportunities.style, sourcing_opportunities.demand_score, sourcing_opportunities.competition_score, sourcing_opportunities.market_opportunity_score, sourcing_opportunities.median_price]
    sorts: [sourcing_opportunities.market_opportunity_score desc]
    limit: 500
    x_axis: sourcing_opportunities.competition_score
    y_axis: sourcing_opportunities.demand_score
    listen: {Snapshot Date: sourcing_opportunities.collection_date_date, Product Type: sourcing_opportunities.product_type, GTM Decision: sourcing_opportunities.market_decision, Style: sourcing_opportunities.style, Material: sourcing_opportunities.material_normalized, Color Family: sourcing_opportunities.color_family}
    row: 4
    col: 0
    width: 12
    height: 8
  - name: ranked_segments
    title: "Product Opportunities — Click a Row to Drill"
    model: etsy_sourcing
    explore: sourcing_opportunities
    type: looker_grid
    fields: [sourcing_opportunities.market_decision, sourcing_opportunities.product_type, sourcing_opportunities.style, sourcing_opportunities.material_normalized, sourcing_opportunities.color_family, sourcing_opportunities.market_opportunity_score, sourcing_opportunities.demand_score, sourcing_opportunities.competition_score, sourcing_opportunities.median_price, sourcing_opportunities.listing_count, sourcing_opportunities.shop_count]
    sorts: [sourcing_opportunities.market_opportunity_score desc]
    limit: 100
    listen: {Snapshot Date: sourcing_opportunities.collection_date_date, Product Type: sourcing_opportunities.product_type, GTM Decision: sourcing_opportunities.market_decision, Style: sourcing_opportunities.style, Material: sourcing_opportunities.material_normalized, Color Family: sourcing_opportunities.color_family}
    row: 4
    col: 12
    width: 12
    height: 8
  - name: competitor_detail
    title: "Competitor Detail"
    model: etsy_sourcing
    explore: competitor_listings
    type: looker_grid
    fields: [competitor_listings.competitor_rank, competitor_listings.competitor_position, competitor_listings.title, competitor_listings.listing_url, competitor_listings.shop_name, competitor_listings.price, competitor_listings.price_vs_segment_median_pct, competitor_listings.num_favorers, competitor_listings.favorite_percentile, competitor_listings.shop_sales_velocity, competitor_listings.shop_rating, competitor_listings.shipping_from_country]
    sorts: [competitor_listings.competitor_rank]
    limit: 200
    listen: {Snapshot Date: competitor_listings.collection_date_date, Product Type: competitor_listings.product_type, GTM Decision: competitor_listings.market_decision, Style: competitor_listings.style, Material: competitor_listings.material_normalized, Color Family: competitor_listings.color_family}
    row: 12
    col: 0
    width: 24
    height: 10
