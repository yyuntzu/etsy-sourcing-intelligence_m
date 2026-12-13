"""Validate paired exports and write an English executive brief."""
from collections import Counter
import csv
from datetime import date
import json
from pathlib import Path

DECISIONS = ("SOURCE", "TEST", "VALIDATE", "WATCH", "AVOID")


def export_paths(folder, day):
    return folder / f"gtm-data-{day}.json", folder / f"market-segments-{day}.csv"


def read_snapshot(folder, day):
    gt_data, segments_csv = export_paths(folder, day)
    data = json.loads(gt_data.read_text(encoding="utf-8"))
    segments = data["opportunities"]
    listings = data["competitors"]
    with segments_csv.open(newline="", encoding="utf-8") as handle:
        csv_rows = list(csv.DictReader(handle))

    decisions = Counter(row["recommended_decision"] for row in segments)
    if (
        not segments or not listings or not csv_rows
        or data["summary"]["collection_date"] != str(day)
        or any(row["collection_date"] != str(day) for row in segments + listings + csv_rows)
        or set(decisions).difference(DECISIONS)
        or Counter(row["recommended_decision"] for row in csv_rows) != decisions
        or len({row["segment_key"] for row in segments}) != len(segments)
        or len({row["listing_id"] for row in listings}) != len(listings)
    ):
        raise ValueError("Export dates, decision counts, or unique keys failed validation.")

    usd_segments = [row for row in segments if row["currency"] == "USD"]
    candidates = [row for row in usd_segments if row["recommended_decision"] in ("SOURCE", "TEST")]
    candidates.sort(key=lambda row: (
        DECISIONS.index(row["recommended_decision"]),
        -row["evidence_score"], -row["market_opportunity_score"], row["segment_key"],
    ))
    summary = {
        "collection_date": str(day),
        "listings": len(listings),
        "usd_listings": sum(row["currency"] == "USD" for row in listings),
        "decisions": {decision: decisions[decision] for decision in DECISIONS},
        "usd_decisions": {decision: sum(row["recommended_decision"] == decision for row in usd_segments)
                          for decision in DECISIONS},
    }
    return summary, candidates


def latest_export_day(folder):
    days = [
        date.fromisoformat(path.name.removeprefix("gtm-data-").removesuffix(".json"))
        for path in folder.glob("gtm-data-????-??-??.json")
    ]
    matching = [day for day in days if all(path.is_file() for path in export_paths(folder, day))]
    if not matching:
        raise ValueError(f"No paired dated exports found in {folder}.")
    return max(matching)


def candidate_label(row):
    attrs = (row["style"], row["color_family"], row["material_normalized"], row["product_type"])
    known = (attr for attr in attrs if attr not in (None, "unspecified", "other_or_unknown", "not_applicable_or_unknown"))
    return " ".join(dict.fromkeys(known)).replace("_", " ").title().replace("|", r"\|")


def supplier_check(row):
    if row["material_normalized"] in ("ceramic", "stoneware", "porcelain"):
        return "Confirm materials, packaging, breakage allowance, MOQ, and landed cost."
    return "Confirm materials, specifications, MOQ, lead time, and landed cost."


def write_brief(folder, day, summary, candidates):
    usd = summary["usd_decisions"]
    lines = [
        "# Etsy Sourcing Executive Brief", "",
        f"**Collection date (UTC)** {day}", "",
        f"The U.S. dollar dashboard scope contains {summary['usd_listings']:,} unique listings. "
        f"The screening model identified {usd['SOURCE']} SOURCE and {usd['TEST']} TEST segments. "
        "Use the shortlist to prioritize supplier validation and small-batch experiments.", "",
        "| Decision | All currencies | USD dashboard |", "|---|---:|---:|",
    ]
    lines.extend(f"| {key} | {summary['decisions'][key]:,} | {usd[key]:,} |" for key in DECISIONS)
    lines.extend(["", "## Priority candidates", ""])
    if candidates:
        lines.extend([
            "| Candidate | Decision | Evidence | Opportunity | Segment listings | Supplier validation |",
            "|---|---|---:|---:|---:|---|",
        ])
        for row in candidates[:5]:
            lines.append(f"| {candidate_label(row)} | {row['recommended_decision']} | "
                         f"{row['evidence_score']:.1f} | {row['market_opportunity_score']:.1f} | "
                         f"{row['segment_listing_count']:,} | {supplier_check(row)} |")
    else:
        lines.append("This snapshot has zero USD segments labeled SOURCE or TEST.")

    lines.extend(["", "## Data quality", ""])
    if "usd_shop_current" in summary and summary["usd_listings"]:
        count = summary["usd_listings"]
        lines.append(f"Shop metrics cover {summary['usd_shop_covered'] / count:.1%} of USD listings, "
                     f"including {summary['usd_shop_current'] / count:.1%} with same-day shop data.")
    else:
        lines.append("Shop freshness requires a warehouse check. The local exports omit shop snapshot dates.")
    lines.extend([
        "", "Opportunity and evidence scores are screening metrics. "
        "Validate actual demand, supplier terms, and currency-normalized pricing before committing inventory.", "",
    ])
    brief = folder / f"executive-brief-{day}.md"
    pending = brief.with_suffix(".md.partial")
    pending.write_text("\n".join(lines), encoding="utf-8")
    pending.replace(brief)
    return brief
