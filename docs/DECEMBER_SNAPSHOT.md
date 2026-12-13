# December 12, 2026 Etsy market snapshot

[Project overview](../README.md) · [Portfolio case study](../portfolio/etsy-sourcing-case-study.md) · [Public aggregate](results/snapshot-2026-12-12.json)

The December collection produced **15,944 observations from 59 searches**, deduplicated to **13,683 listings**. The opportunity and evidence rules produced **1,725 product segments** across all currencies. The USD dashboard counted **10,882 listings** and **1,385 segments**.

| Decision | All currencies | USD dashboard |
|---|---:|---:|
| SOURCE | 0 | 0 |
| TEST | 13 | 11 |
| VALIDATE | 99 | 84 |
| WATCH | 1,009 | 820 |
| AVOID | 604 | 470 |

## Leading USD TEST candidates

| Product segment | Evidence | Opportunity | Segment listings |
|---|---:|---:|---:|
| Talavera ceramic dinnerware set | 82.6 | 61.2 | 34 |
| Blue-and-white Talavera ceramic spoon rest | 80.9 | 63.1 | 13 |
| Rustic ceramic mug | 78.9 | 64.4 | 27 |
| Neutral Talavera ceramic spoon rest | 76.8 | 60.3 | 15 |
| Multicolor Talavera ceramic planter | 75.1 | 60.3 | 17 |

Among all USD listings, **84.1%** had usable shop metrics and **62.5%** had same-day shop metrics. Segment prices are calculated before dashboard filtering and can mix currencies. Use real supplier quotes, packaging and breakage estimates, and a controlled trial to evaluate commercial viability. [Scoring methodology](METHODOLOGY.md) · [Known limitations](LIMITATIONS.md)

## Verification

The paired JSON and CSV export totals were reconciled with the December BigQuery verification receipt. The live English Executive Decision page was checked separately on December 13 and matched the December listing and segment totals, TEST and SOURCE counts, shop coverage, and leading candidates. Saved dashboard images depict the separate September 24 baseline. [September baseline and captures](RESULTS.md)

Run `python3 scripts/verify_snapshot.py --date 2026-12-12` from the repository root to check the included aggregate. The aggregate records the private export SHA-256 hashes. Its public copy contains no individual listing or shop records.
