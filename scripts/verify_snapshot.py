"""Verify the public aggregate, optionally against the owner's private export."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "docs/results/snapshot-2026-09-24.json"
DECISIONS = ("SOURCE", "TEST", "VALIDATE", "WATCH", "AVOID")
DECEMBER_DAY = "2026-12-12"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_capture_hashes(captures):
    for capture in captures["images"]:
        expected = capture["sha256"]
        actual = hashlib.sha256((ROOT / capture["file"]).read_bytes()).hexdigest()
        require(actual == expected, f"Capture image hash mismatch: {capture['file']}")


def verify_december(source: Path | None = None):
    result = json.loads((ROOT / f"docs/results/snapshot-{DECEMBER_DAY}.json").read_text())
    require(result["collection_date"] == DECEMBER_DAY, "Collection date mismatch")
    counts, usd_counts = result["decisions"], result["usd_decisions"]
    require(set(counts) == set(usd_counts) == set(DECISIONS), "Unexpected decision categories")
    require(all(0 <= usd_counts[label] <= counts[label] for label in DECISIONS), "Invalid decision counts")
    currency_counts = result["segments_by_representative_currency"]
    require(sum(counts.values()) == sum(currency_counts.values()), "Segment total mismatch")
    require(sum(usd_counts.values()) == currency_counts["USD"], "USD segment total mismatch")
    require(0 < result["usd_listings"] <= result["listings"] <= result["search_observations"],
            "Invalid listing and observation totals")
    shop = result["usd_shop_metrics"]
    require(0 <= shop["same_day"] <= shop["available"] <= result["usd_listings"], "Invalid shop coverage")
    captures = json.loads((ROOT / f"docs/results/dashboard-captures-{DECEMBER_DAY}.json").read_text())
    require(captures["collection_date"] == DECEMBER_DAY, "Capture snapshot date mismatch")
    capture_usd = captures["usd_dashboard"]
    for capture, listings, decisions in (
        (captures["all_currencies"], result["listings"], counts),
        (capture_usd, result["usd_listings"], usd_counts),
    ):
        require(capture["listings"] == listings and capture["segments"] == sum(decisions.values())
                and capture["decisions"] == decisions, "Capture metrics mismatch")
    require(capture_usd["shop_metrics"] == shop, "Capture shop coverage mismatch")
    require(capture_usd["candidate_segment_keys"] == sum(usd_counts[k] for k in ("SOURCE", "TEST", "VALIDATE")),
            "Capture candidate key mismatch")
    verify_capture_hashes(captures)
    if source:
        raw = source.read_bytes()
        expected = result["private_export_sha256"][f"gtm-data-{DECEMBER_DAY}.json"]
        require(hashlib.sha256(raw).hexdigest() == expected, "Source SHA-256 mismatch")
        data = json.loads(raw)
        opportunities, competitors = data["opportunities"], data["competitors"]
        require({r["collection_date"] for r in opportunities + competitors} == {DECEMBER_DAY},
                "Export date mismatch")
        require(len(competitors) == len({r["listing_id"] for r in competitors}) == result["listings"],
                "Listing records mismatch")
        require(len(opportunities) == len({r["segment_key"] for r in opportunities}) == sum(counts.values()),
                "Segment records mismatch")
        require(Counter(r["currency"] for r in opportunities) == currency_counts, "Currency totals mismatch")
        require(sum(r["currency"] == "USD" for r in competitors) == result["usd_listings"],
                "USD listing count mismatch")
        require(Counter(r["recommended_decision"] for r in opportunities) == Counter(counts),
                "All-currency decision totals mismatch")
        usd = [r for r in opportunities if r["currency"] == "USD"]
        require(Counter(r["recommended_decision"] for r in usd) == Counter(usd_counts),
                "USD decision totals mismatch")
        groups = {(r["recommended_decision"], tuple(r["segment_key"].split("|")[2:7])) for r in usd
                  if r["recommended_decision"] in ("SOURCE", "TEST", "VALIDATE")}
        require(len(groups) == capture_usd["candidate_display_groups"], "Candidate label-group mismatch")
    print(f"Verified {DECEMBER_DAY}: {result['listings']:,} listings; {sum(counts.values()):,} segments")
    print("USD | " + " | ".join(f"{label}: {usd_counts[label]:,}" for label in DECISIONS))
    print("Scope: private source hash and records checked." if source else "Scope: included aggregate consistency only; no cloud calls.")
    return result


def verify(source: Path | None = None):
    result = json.loads(SUMMARY.read_text())
    counts = result["evidence_adjusted_decisions"]
    require(set(counts) == set(DECISIONS), "Unexpected decision categories")
    require(all(type(n) is int and n >= 0 for n in counts.values()), "Invalid counts")
    require(sum(counts.values()) == result["opportunity_segments"], "Segment total mismatch")
    require(result["competitor_rows"] == result["unique_competitor_listings"], "Duplicate competitor rows")
    require(sum(result["segments_by_representative_currency"].values()) == result["opportunity_segments"], "Currency total mismatch")
    dashboard = result["dashboard_usd"]
    require(dashboard["collection_date"] == result["collection_date"], "Dashboard date mismatch")
    require(sum(dashboard["decisions"].values()) == dashboard["segments"], "Dashboard segment total mismatch")
    captures = json.loads((ROOT / f"docs/results/dashboard-captures-{result['collection_date']}.json").read_text())
    require(captures["collection_date"] == result["collection_date"], "Capture snapshot date mismatch")
    require(captures["dashboard_usd"] == dashboard, "Capture metrics mismatch")
    verify_capture_hashes(captures)
    if source:
        raw = source.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == result["source_sha256"], "Source SHA-256 mismatch")
        data = json.loads(raw)
        opportunities, competitors = data["opportunities"], data["competitors"]
        require(len(opportunities) == len({r["segment_key"] for r in opportunities}) == result["opportunity_segments"], "Segment records mismatch")
        require(len(competitors) == len({r["listing_id"] for r in competitors}) == result["unique_competitor_listings"], "Listing records mismatch")
        require({r["collection_date"] for r in opportunities + competitors} == {result["collection_date"]}, "Collection date mismatch")
        actual = Counter(r["recommended_decision"] for r in opportunities)
        require(not (set(actual) - set(DECISIONS)), "Unknown source decision")
        require(all(actual[k] == counts[k] for k in DECISIONS), "Decision records mismatch")
        require(dict(Counter(r["currency"] for r in opportunities)) == result["segments_by_representative_currency"], "Currency records mismatch")
        exported = data["summary"]
        require(exported["collection_date"] == result["collection_date"], "Export date mismatch")
        require(exported["opportunity_segments"] == len(opportunities), "Export segment total mismatch")
        require(exported["competitor_listings"] == len(competitors), "Export listing total mismatch")
        require(all(exported[f"evidence_adjusted_{k.lower()}"] == counts[k] for k in DECISIONS), "Export summary mismatch")
        usd = [r for r in opportunities if r["currency"] == "USD"]
        require(len(usd) == dashboard["segments"], "USD segment mismatch")
        require(sum(r["currency"] == "USD" for r in competitors) == dashboard["listing_rows"], "USD listing mismatch")
        require(all(sum(r["recommended_decision"] == k for r in usd) == dashboard["decisions"][k] for k in DECISIONS), "USD decision mismatch")
        candidates = [r for r in usd if r["recommended_decision"] in ("SOURCE", "TEST", "VALIDATE")]
        groups = {(r["recommended_decision"], tuple(r["segment_key"].split("|")[2:7])) for r in candidates}
        require(len(candidates) == dashboard["candidate_segment_keys"], "Candidate key mismatch")
        require(len(groups) == dashboard["candidate_display_groups"], "Candidate label-group mismatch")
    print(f"Verified {result['collection_date']}: {result['unique_competitor_listings']:,} listings; {result['opportunity_segments']:,} segments")
    print(" | ".join(f"{k}: {counts[k]:,}" for k in DECISIONS))
    print("Scope: private source hash and records checked." if source else "Scope: included aggregate consistency only; no cloud calls.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", choices=("2026-09-24", DECEMBER_DAY), default="2026-09-24")
    parser.add_argument("--source", type=Path, help="Optional private source JSON; never redistributed")
    args = parser.parse_args()
    if args.date == DECEMBER_DAY:
        verify_december(args.source)
    else:
        verify(args.source)
