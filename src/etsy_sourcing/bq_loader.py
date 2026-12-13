import argparse, json
from pathlib import Path
from google.cloud import bigquery
from .settings import Settings
LISTING_SCHEMA=[bigquery.SchemaField("collection_timestamp","TIMESTAMP"),bigquery.SchemaField("collection_date","DATE"),bigquery.SchemaField("run_id","STRING"),bigquery.SchemaField("query_id","STRING"),bigquery.SchemaField("query_group","STRING"),bigquery.SchemaField("product_family","STRING"),bigquery.SchemaField("market_scope","STRING"),bigquery.SchemaField("keywords","STRING"),bigquery.SchemaField("search_rank","INTEGER"),bigquery.SchemaField("source","STRING"),bigquery.SchemaField("listing_id","INTEGER"),bigquery.SchemaField("shop_id","INTEGER"),bigquery.SchemaField("raw_json","JSON")]
SHOP_SCHEMA=[bigquery.SchemaField("collection_timestamp","TIMESTAMP"),bigquery.SchemaField("collection_date","DATE"),bigquery.SchemaField("run_id","STRING"),bigquery.SchemaField("source","STRING"),bigquery.SchemaField("shop_id","INTEGER"),bigquery.SchemaField("raw_json","JSON")]

def rows(paths):
    for path in paths:
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    # BigQuery's streaming API expects JSON-typed field values as
                    # serialized JSON rather than a nested Python dictionary.
                    if isinstance(row.get("raw_json"), (dict, list)):
                        row["raw_json"] = json.dumps(row["raw_json"], ensure_ascii=False)
                    yield row

def load(client, table_id, paths, schema):
    table = client.create_table(bigquery.Table(table_id, schema=schema), exists_ok=True)
    existing = {field.name for field in table.schema}
    missing = [field for field in schema if field.name not in existing]
    if missing:
        table.schema = list(table.schema) + missing
        client.update_table(table, ["schema"])
    batch = list(rows(paths))
    if not batch: print("No rows for", table_id); return
    batch_size = 500
    for offset in range(0, len(batch), batch_size):
        errors = client.insert_rows_json(table_id, batch[offset:offset + batch_size])
        if errors: raise RuntimeError(errors[:5])
    print(f"Inserted {len(batch)} rows into {table_id}")

def main():
    p=argparse.ArgumentParser(); p.add_argument("--local-dir",default="data/raw"); p.add_argument("--collection-date", help="Only load one YYYY-MM-DD partition"); p.add_argument("--schema-only", action="store_true", help="Create or update BigQuery table schemas without inserting rows"); a=p.parse_args(); s=Settings()
    if not s.gcp_project_id: raise ValueError("Missing GCP_PROJECT_ID")
    c=bigquery.Client(project=s.gcp_project_id); ds=f"{s.gcp_project_id}.{s.bq_raw_dataset}"; d=bigquery.Dataset(ds); d.location="US"; c.create_dataset(d,exists_ok=True)
    base=Path(a.local_dir)
    partition = f"collection_date={a.collection_date}" if a.collection_date else None
    listing_base = base/"listings"/partition if partition else base/"listings"
    shop_base = base/"shops"/partition if partition else base/"shops"
    listing_paths = [] if a.schema_only else list(listing_base.rglob("*.jsonl"))
    shop_paths = [] if a.schema_only else list(shop_base.rglob("*.jsonl"))
    load(c,f"{ds}.listings_raw",listing_paths,LISTING_SCHEMA)
    load(c,f"{ds}.shops_raw",shop_paths,SHOP_SCHEMA)
if __name__ == "__main__": main()
