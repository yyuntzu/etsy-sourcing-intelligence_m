---
name: etsy-market-refresh
description: Refresh the Etsy sourcing intelligence snapshot, publish verified BigQuery data for the existing Looker Studio dashboard, and produce an English executive brief. Use when asked for the latest Etsy product information, an Etsy market refresh, new sourcing candidates, or a dashboard update, including "我要 Etsy 最新的商品資訊" and "更新 Etsy 採購候選". Prior results and dataflow questions are read-only.
---

# Etsy Market Refresh

Run from the root of the Etsy sourcing intelligence repository. Use its `.venv/bin/python` or an equivalent environment with the project dependencies. Read [executive-brief.md](references/executive-brief.md) for how to present the results.

## Select the operation

- A request for fresh Etsy data, a sourcing refresh, or a dashboard update calls for the full command below.
- A request for a previous result calls for the local command. Pass `--date YYYY-MM-DD` to select a specific snapshot.
- A question about the dataflow calls for `docs/dataflow-guide.html` or `docs/PROJECT_STRUCTURE.md` and requires no execution.

```bash
.venv/bin/python -m scripts.refresh_etsy_market
.venv/bin/python -m scripts.refresh_etsy_market --existing
```

The full command reuses today's verified UTC snapshot when available. Otherwise it resumes collection, validates BigQuery load jobs, builds and tests dbt in a working dataset, reconciles both exports, and only then publishes the dated rows to the live dashboard and segment marts. Normal runtime approvals, Etsy credentials, Google Application Default Credentials, and the repository's dbt profile apply. Use the command's reported status and paths. A failed refresh can be resumed with the same command after the reported issue is addressed. Never substitute a prior snapshot for a failed refresh without labeling its date and status.

## Verify Looker Studio

For a cloud run, the receipt verifies the live BigQuery results. If a signed-in browser and report permissions are available, open the existing report, use its **Refresh data** action when permitted, and match the displayed snapshot date and USD listing, SOURCE, and TEST counts to the receipt. Use the existing filters and report configuration. If date or counts are unavailable or differ, report which check is pending or mismatched. An inaccessible report does not block delivery of the verified BigQuery and export results.

[Looker Studio report](https://datastudio.google.com/u/1/reporting/dedfb652-1316-4eaa-8ce3-529b1097f05c/page/p_2lgajk2m7d)

## Deliver

Write the response in English. State the UTC snapshot date, whether it was published or reused, and the Looker Studio verification status. Link the English brief, CSV, JSON, and dashboard. Summarize the highest-priority USD candidates and their next supplier checks from the brief. Report same-day shop coverage if present in the receipt.
