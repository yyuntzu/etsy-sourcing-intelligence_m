# Implementation status and roadmap

[Project overview](../README.md)

## Present in the code

- Configurable search markets and Mexican/control positioning.
- Python collection and BigQuery loading; optional Cloud Storage copy.
- dbt staging, listing deduplication, deterministic taxonomy, and shop metrics.
- Market segmentation, opportunity scores, evidence rules, concentration measures, and comparison marts.
- Dashboard-ready mart, Looker Studio configuration, and optional LookML templates.
- Standalone economics helper and local Python tests.

These describe repository capabilities, not a claim that every path has been re-executed against live services in this packaging review.

## Priority 1: strengthen reproducibility and correctness

- Normalize prices across currencies or partition markets by currency before scoring.
- Add immutable run identifiers and explicit collection-completeness checks.
- Test loading and retry behavior against duplicate and partial runs.
- Record source commit, configuration, run metadata, and data coverage alongside each export.
- Expand local and SQL tests beyond the current small test suite.

## Priority 2: strengthen evidence

- Calculate favorite deltas and 7/28-day momentum from consistent snapshots.
- Expose missing-shop coverage and reused-record age prominently.
- Evaluate taxonomy accuracy and investigate unknown values.
- Revalidate score thresholds against observed outcomes.

## Priority 3: connect analytics to sourcing

- Add actual supplier quotes, MOQ, lead times, landed costs, and category-specific breakage assumptions.
- Integrate validated economics with the evidence-based shortlist.
- Run a controlled small-batch pilot and measure conversion and contribution margin.
- Consider generated narrative briefs only after their underlying evidence is validated.

## Presentation follow-up

- Two existing English Looker Studio pages are now documented with screenshots and source links. Verify intended viewer access before sharing the live link publicly.
- Confirm personal role/contributions before adapting the case study to first-person job applications.
- Build the portfolio website around the reviewed case study.
