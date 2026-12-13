# Packaging changes and rationale

Updated September 24, 2026. Public documentation is in English.

| Change | Why |
|---|---|
| Refreshed README, results, case study, and illustrations to September 24 | Removes stale dates and conflicting snapshot claims. |
| Reconnected Looker Studio to the pipeline's actual dbt mart | Resolves the stale-dataset cause of the date mismatch. |
| Replaced public dashboard screenshots with new live captures | Makes the visuals match the latest verified data. |
| Added separate all-currency and USD totals | Explains scope differences without mislabeling them as date defects. |
| Reconciled 94 candidate segment keys to 92 table label groups | Documents the actual table grain. |
| Preserved shop freshness and currency caveats | Avoids implying that presentation consistency fixes analytical limitations. |
| Updated aggregate source hash, capture hashes, and verification | Makes current claims inspectable without distributing listing-level data. |
| Regenerated the allowlisted public package | Excludes credentials, raw payloads, private exports, local reports, and reference repositories. |

## Preserved scope

Collection and scoring algorithms were not redesigned. The refresh executed the existing pipeline, using bounded shop collection and atomic raw loads operationally. No commercial outcome, individual contribution history, or new report-sharing permission is asserted. The reference repositories were not edited or used as a portfolio base.

Historical local reports and exports remain archival evidence of their original dates. They are not current published results and are not silently relabeled. The package is source code and English portfolio content, not a finished portfolio website.
