-- Looker Studio embedded BigQuery custom query: latest available USD snapshot.
-- Listing grain. Use representative rows for segment charts only.
SELECT c.* REPLACE(CONCAT('SEG|', c.segment_key) AS segment_key),
  CONCAT(c.product_type, ' / ', c.style, ' / ', c.pattern, ' / ', c.material, ' / ', c.color_family) AS segment_label,
  IF(c.is_segment_representative, 1, 0) AS segment_count,
  IF(c.is_segment_representative AND c.recommended_decision = 'TEST', 1, 0) AS test_count,
  IF(c.is_segment_representative AND c.recommended_decision = 'SOURCE', 1, 0) AS source_count,
  IF(c.is_segment_representative AND c.recommended_decision = 'VALIDATE', 1, 0) AS validate_count,
  IF(c.shop_metrics_collection_date IS NOT NULL, 1.0, 0.0) AS shop_metrics_coverage,
  CASE c.recommended_decision WHEN 'SOURCE' THEN 1 WHEN 'TEST' THEN 2 WHEN 'VALIDATE' THEN 3 WHEN 'WATCH' THEN 4 ELSE 5 END AS decision_order
FROM `focus-heuristic-438521-v4.eccomerce_analyst.mart_looker_studio_gtm` c
WHERE c.collection_date = (SELECT MAX(collection_date) FROM `focus-heuristic-438521-v4.eccomerce_analyst.mart_looker_studio_gtm`)
  AND c.currency = 'USD'
