connection: "YOUR_BIGQUERY_CONNECTION"

include: "/views/*.view.lkml"
include: "/dashboards/*.dashboard.lookml"

explore: sourcing_opportunities {
  label: "GTM Opportunity"
  description: "Start here to rank product segments, then drill into competitor listings."

  join: competitor_listings {
    type: left_outer
    relationship: one_to_many
    sql_on: ${sourcing_opportunities.collection_date} = ${competitor_listings.collection_date}
      AND ${sourcing_opportunities.product_type} = ${competitor_listings.product_type}
      AND ${sourcing_opportunities.style} = ${competitor_listings.style}
      AND ${sourcing_opportunities.material_normalized} = ${competitor_listings.material_normalized}
      AND ${sourcing_opportunities.color_family} = ${competitor_listings.color_family} ;;
  }
}

explore: competitor_listings {
  label: "Competitor Detail"
  description: "Listing and shop detail benchmarked against the relevant product segment."
}
