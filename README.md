# Etsy Sourcing Intelligence

**A marketplace analytics MVP that uses Etsy search data to shortlist products for sourcing in Mexico and small-batch testing in the U.S.**

Python · Etsy Open API · BigQuery · dbt · Looker Studio

[Methodology](docs/METHODOLOGY.md) · [Dashboard walkthrough](docs/DASHBOARD_WALKTHROUGH.md) · [Portfolio case study](portfolio/etsy-sourcing-case-study.md) · [Run the project](docs/QUICKSTART.md)

## Business problem

Which products could be sourced in Mexico and are worth testing in small batches on Etsy in the U.S.?

The current search set covers woven tote bags, spoon rests, pottery, and Cerámica Servin benchmarks. A Talavera spoon rest can compete in searches for `talavera spoon rest`, `ceramic spoon rest`, `blue white ceramic spoon rest`, and `spoon rest housewarming gift`. These searches capture different ways a buyer might discover the same product. [Search configuration](config/queries.yaml)

Etsy data helps prioritize product segments for supplier research. Supplier quotes, samples, and pilot results determine whether a specific product is viable.

## Latest verified snapshot

The **December 12, 2026 (UTC)** snapshot contains **15,944 search observations** from 59 searches. Deduplication yields **13,683 unique listings**. The totals below were reconciled against the paired local exports and the published BigQuery data recorded in the refresh receipt.

| Measure | All-currency export | USD dashboard scope |
|---|---:|---:|
| Unique listings | 13,683 | 10,882 |
| Product segments | 1,725 | 1,385 |
| `SOURCE` | 0 | 0 |
| `TEST` | 13 | 11 |
| `VALIDATE` | 99 | 84 |
| `WATCH` | 1,009 | 820 |
| `AVOID` | 604 | 470 |

The highest-evidence USD `TEST` segments were **Talavera ceramic dinnerware sets** (opportunity 61.2, evidence 82.6, 34 listings), **blue-and-white Talavera ceramic spoon rests** (63.1, 80.9, 13 listings), and **rustic ceramic mugs** (64.4, 78.9, 27 listings). The 11 USD `TEST` segments are candidates for controlled trials after supplier checks. The 84 `VALIDATE` segments need more evidence before a trial.

Among all USD listings, **84.1%** have current or historical shop metrics and **62.5%** have same-day shop metrics. USD segment counts use the currency of each segment's representative listing. Segment prices are aggregated upstream and can still mix currencies.

The December results are available as a shareable aggregate with verification details. The September baseline remains available with its original case study evidence and dashboard captures. [December results and verification](docs/DECEMBER_SNAPSHOT.md) · [September results and provenance](docs/RESULTS.md)

## How products are screened

1. **Build comparable product segments.** Collect active listings with U.S. buyer settings. Keep each search appearance for benchmarking, count each listing once per collection date, and group listings by product attributes such as type, style, material, and color.
2. **Score the market opportunity.** The model weights demand signals at **60%**, competition advantage at **30%**, and asking-price level at **10%**. Demand uses median favorites and median shop sales velocity. Competition uses listing and shop counts. Price power uses the segment's median asking price. [Opportunity scoring SQL](dbt/models/marts/mart_sourcing_opportunities.sql)
3. **Apply the evidence rules.** Evidence combines listing count (35 points), shop count (25), average search coverage per listing (20), snapshot count (10), and score stability (10). The two scores together determine the decision. [Evidence scoring SQL](dbt/models/marts/mart_opportunity_evidence.sql)

| Decision | Rule | What it means |
|---|---|---|
| `SOURCE` | Opportunity ≥75 and evidence ≥70 | Prioritize sourcing due diligence |
| `TEST` | Opportunity ≥75 and evidence 40–<70, or opportunity 60–<75 and evidence ≥70 | Consider a controlled trial after supplier checks |
| `VALIDATE` | Opportunity ≥75 and evidence <40, or opportunity 60–<75 and evidence 40–<70 | Gather more evidence before a trial |
| `WATCH` | Remaining combinations with opportunity ≥45 | Monitor |
| `AVOID` | Opportunity <45 | Deprioritize |

Before buying inventory, verify supplier origin and specifications, minimum order quantity, lead time, landed cost, packaging, expected breakage, and unit contribution margin. Active listings provide asking prices, favorites indicate shopper interest, and shop sales velocity reflects the entire shop's sales history. Use a pilot to measure conversion and realized margin. [Methodology](docs/METHODOLOGY.md) · [Limitations](docs/LIMITATIONS.md)

## Looker Studio dashboard

![December Overview showing the December 12 BigQuery totals across all currencies](docs/images/dashboard/december-overview-2026-12-12.png)

The **December Overview** shows the fixed December 12 BigQuery snapshot across all currencies. Its **Snapshot Data** page queries the same date directly in BigQuery. The English Executive Decision and Price vs Demand pages show the USD subset and select the latest published warehouse date. The screenshots below show December 12. [Dashboard walkthrough](docs/DASHBOARD_WALKTHROUGH.md) · [Open December Overview](https://datastudio.google.com/u/1/reporting/2f85a441-ecf6-4172-9412-5b13cd118aaa/page/87UFG)

<details>
<summary>December USD dashboard screenshots</summary>

![Executive Decision dashboard for the December 12, 2026 USD snapshot](docs/images/dashboard/executive-decision-2026-12-12.png)

![Price vs Demand dashboard for the December 12, 2026 USD snapshot](docs/images/dashboard/price-vs-demand-2026-12-12.png)

</details>

## Data pipeline

```mermaid
flowchart LR
    Q[Configured search markets] --> A[Etsy API / Python]
    A --> R[Date-partitioned JSONL]
    R --> B[BigQuery raw tables]
    R -. optional copy .-> G[Cloud Storage]
    B --> S[dbt staging]
    S --> I[Deduplication and taxonomy]
    I --> M[Market segment metrics]
    I --> D[Search-market benchmarks]
    M --> E[Opportunity and evidence scores]
    E --> C[Shortlist and competitor marts]
    C --> J[Dashboard mart]
    D --> J
    J --> L[Looker Studio]
    J --> X[Local JSON export]
    E --> Y[Local CSV export]
```

Mexican-positioned searches and broader category or aesthetic searches are benchmarked separately from the opportunity score. The labels describe search positioning. Verify manufacturing origin directly with the supplier.

## Explore without cloud access

```bash
python3 scripts/verify_snapshot.py
python3 scripts/verify_snapshot.py --date 2026-12-12
```

These commands check the September and December aggregates and their dashboard capture hashes. The showcase includes both public aggregates and omits private listing-level data and credentials.

## Run the pipeline

Follow the setup guide to configure Etsy credentials, BigQuery, and dbt. In Codex, invoke `$etsy-market-refresh` to reuse today's verified UTC snapshot or collect and validate a new one. The setup guide also covers validating existing local exports. [Setup and execution guide](docs/QUICKSTART.md)

## Repository map

```text
.agents/skills/  Codex refresh workflow
config/          Search markets and collection settings
src/             Python collection, loading, and economics prototype
dbt/             SQL transformations, model descriptions, and tests
looker-studio/   Primary dashboard setup and SQL
looker/          Optional LookML starting point
scripts/         Refresh, exports, snapshot verification, and packaging
tests/           Local Python tests
docs/            Methods, results, limitations, setup, and validation
portfolio/       English case study for a future portfolio website
```

[File-by-file guide](docs/PROJECT_STRUCTURE.md)
[Data-flow guide in Traditional Chinese](docs/dataflow-guide.html)

## Limits on sourcing decisions

The configured searches return a sample of active listings. Currency normalization and integration of supplier quotes and realized margins remain open. Shop data may be missing or carried forward from earlier dates. A same-day run of the standalone collector can overwrite local query files. [Known limitations](docs/LIMITATIONS.md) · [Roadmap](docs/ROADMAP.md)

## Documentation

- [Dashboard screenshots and walkthrough](docs/DASHBOARD_WALKTHROUGH.md)
- [Portfolio case study](portfolio/etsy-sourcing-case-study.md)
- [September analysis report](docs/CURRENT_REPORT.md)
- [September results and provenance](docs/RESULTS.md)
- [Methodology](docs/METHODOLOGY.md)
- [Setup and execution](docs/QUICKSTART.md)
- [Looker Studio configuration](looker-studio/README.md)
- [Validation record](docs/VALIDATION.md)
- [GitHub publishing and package contents](docs/GITHUB_SETUP.md)
- [What changed and why](docs/PACKAGING_NOTES.md)
