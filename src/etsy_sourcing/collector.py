from __future__ import annotations
import argparse, logging, yaml
from datetime import datetime, timezone
from typing import Any, Dict, List
from .client import EtsyClient, EtsyAPIError
from .io import write_jsonl
from .settings import Settings
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def infer_product_family(query: Dict[str, Any], config: Dict[str, Any] | None = None) -> str:
    """Return an explicit family while keeping older query files compatible."""
    if query.get("product_family"):
        return str(query["product_family"])
    query_id = str(query.get("query_id", ""))
    prefix_map = (config or {}).get("taxonomy", {}).get("query_prefix_product_family", {})
    for prefix, family in prefix_map.items():
        if query_id.startswith(prefix):
            return str(family)
    if query_id.startswith("runner_"):
        return "table_runner"
    if query_id.startswith("tote_"):
        return "textile_accessory"
    if query_id.startswith("candle_"):
        return "candle"
    return "ceramic_tabletop"

def load_config(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def collect(config_path: str, query_prefix: str | None = None, skip_shop_details: bool = False,
            *, client: EtsyClient | None = None, collected_at: datetime | None = None,
            resume_listings: bool = False) -> None:
    settings = Settings(); client = client or EtsyClient(settings); cfg = load_config(config_path)
    collected_at = collected_at or datetime.now(timezone.utc)
    date_partition = collected_at.date().isoformat()
    ccfg = cfg.get("collection", {}); mcfg = cfg.get("market", {})
    unique_shop_ids = set()
    queries = cfg["queries"]
    if query_prefix:
        queries = [q for q in queries if str(q.get("query_id", "")).startswith(query_prefix)]
        if not queries:
            raise ValueError(f"No queries found with prefix: {query_prefix}")
    for q in queries:
        path = settings.raw_data_dir / "listings" / f"collection_date={date_partition}" / f"{q['query_id']}.jsonl"
        if resume_listings and path.is_file():
            continue
        rows: List[Dict[str, Any]] = []
        logger.info("Collecting %s", q["keywords"])
        try:
            listings = client.iter_active_listings(
                keywords=q["keywords"], page_size=int(ccfg.get("page_size", 100)),
                max_pages=int(ccfg.get("max_pages_per_query", 3)),
                sort_on=ccfg.get("sort_on", "score"), sort_order=ccfg.get("sort_order", "desc"),
                buyer_country=mcfg.get("buyer_country", "US"), currency=mcfg.get("currency", "USD"),
                is_safe=bool(mcfg.get("is_safe", True)), shop_location=q.get("shop_location"),
                min_price=q.get("min_price"), max_price=q.get("max_price"))
            for rank, listing in enumerate(listings, start=1):
                sid = listing.get("shop_id")
                if sid: unique_shop_ids.add(int(sid))
                rows.append({"collection_timestamp": collected_at.isoformat(), "collection_date": date_partition,
                             "query_id": q["query_id"], "query_group": q.get("query_group"),
                             "product_family": infer_product_family(q, cfg),
                             "market_scope": q.get("market_scope", "unclassified"),
                             "keywords": q["keywords"], "search_rank": rank, "source": "etsy_open_api_v3",
                             "listing_id": listing.get("listing_id"), "shop_id": sid, "raw_json": listing})
        except EtsyAPIError as exc:
            if resume_listings:
                raise
            logger.error("Query failed: %s", exc); continue
        if resume_listings:
            pending = path.with_suffix(".jsonl.partial")
            logger.info("Saved %s rows for %s", write_jsonl(pending, rows), q["query_id"])
            pending.replace(path)
            continue
        logger.info("Wrote %s rows to %s", write_jsonl(path, rows), path)

    if ccfg.get("fetch_shop_details", True) and not skip_shop_details:
        shop_rows = []
        for shop_id in sorted(unique_shop_ids):
            try:
                shop = client.get_shop(shop_id)
                shop_rows.append({"collection_timestamp": collected_at.isoformat(), "collection_date": date_partition,
                                  "source": "etsy_open_api_v3", "shop_id": shop_id, "raw_json": shop})
            except EtsyAPIError as exc:
                logger.warning("Failed shop %s: %s", shop_id, exc)
        path = settings.raw_data_dir / "shops" / f"collection_date={date_partition}" / "shops.jsonl"
        logger.info("Wrote %s shop rows to %s", write_jsonl(path, shop_rows), path)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config/queries.yaml")
    p.add_argument("--query-prefix", help="Only collect query IDs beginning with this prefix")
    p.add_argument("--skip-shop-details", action="store_true", help="Collect listings without calling the shop-detail endpoint")
    a = p.parse_args()
    collect(a.config, query_prefix=a.query_prefix, skip_shop_details=a.skip_shop_details)
if __name__ == "__main__": main()
