# Known limitations

[Project overview](../README.md)

## Interpretation

- Search results are a configured sample, not the complete Etsy marketplace.
- Favorites and shop sales velocity are proxies; neither measures listing-level unit sales.
- Mexican-positioned search differences are descriptive associations, not causal estimates of an origin premium.
- Scoring weights and evidence thresholds are heuristics. No conversion or profit calibration is demonstrated.
- No realized revenue, supplier agreement, inventory purchase, or successful pilot is claimed.

## Implementation

1. **Currency aggregation:** staging retains original price currencies. `mart_market_segments.sql` groups by product attributes without currency normalization or a currency grouping key. The exported representative currency does not establish that all prices within its segment share that currency. A USD filter in a downstream dashboard cannot repair upstream mixed-currency aggregation. Normalize currency or rebuild currency-specific segments, then recompute scores before using price comparisons for a sourcing decision.
2. **Snapshot preservation:** `io.write_jsonl` opens files with mode `w`; the collector uses date/query paths. Same-day reruns may overwrite prior output. Use unique run identifiers or an explicit no-overwrite policy in a future implementation.
3. **Shop coverage and freshness:** API limits can leave shop fields missing, and the fact model can reuse earlier shop records. Zero/missing-value handling may affect scores. Expose coverage and age with recommendations.
4. **Reproduction and freshness:** the September 24 refresh passed the documented warehouse and export checks. Future API responses may differ, and historical shop metrics remain when fresh records are unavailable. Stored screenshots must be regenerated after a future refresh; the live query selects the latest date automatically.
5. **Taxonomy:** deterministic rules can misclassify products or leave attributes unknown. Origin/style signals are not verified provenance.
6. **Load/retry behavior:** do not assume reruns are transactionally idempotent or that a partial collection represents a complete marketplace sample. Inspect logs and destination tables when operating the pipeline.
7. **Dashboard grain:** the main dashboard mart contains listing-level rows. Use representative rows for segment summaries and distinct counts where documented; summing repeated segment measures inflates totals.
8. **Economics prototype:** the Python margin helper uses illustrative assumptions and different decision thresholds from the evidence mart. It is not integrated supplier validation.

## Publication scope

The public package contains code, documentation, and an aggregate September 24 summary. It excludes raw payloads, listing-level exports, credentials, reference repositories, and machine-specific artifacts. Access to the underlying APIs and warehouse is required to produce new results. The source export hash allows the owner to check provenance without redistributing competitor records.
