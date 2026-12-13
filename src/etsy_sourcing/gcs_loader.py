import argparse
from pathlib import Path
from google.cloud import storage
from .settings import Settings

def main():
    p = argparse.ArgumentParser(); p.add_argument("--local-dir", default="data/raw"); a = p.parse_args()
    s = Settings()
    if not s.gcs_bucket: raise ValueError("Missing GCS_BUCKET")
    client = storage.Client(project=s.gcp_project_id or None); bucket = client.bucket(s.gcs_bucket); base = Path(a.local_dir)
    for path in base.rglob("*.jsonl"):
        name = f"raw/{path.relative_to(base).as_posix()}"; bucket.blob(name).upload_from_filename(path)
        print(f"gs://{s.gcs_bucket}/{name}")
if __name__ == "__main__": main()
