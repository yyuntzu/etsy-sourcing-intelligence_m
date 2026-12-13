from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()

@dataclass(frozen=True)
class Settings:
    etsy_api_keystring: str = os.getenv("ETSY_API_KEYSTRING", "")
    etsy_shared_secret: str = os.getenv("ETSY_SHARED_SECRET", "")
    etsy_access_token: str = os.getenv("ETSY_ACCESS_TOKEN", "")
    gcp_project_id: str = os.getenv("GCP_PROJECT_ID", "")
    gcs_bucket: str = os.getenv("GCS_BUCKET", "")
    bq_raw_dataset: str = os.getenv("BQ_RAW_DATASET", "etsy_raw")
    bq_analytics_dataset: str = os.getenv("BQ_ANALYTICS_DATASET", "etsy_analytics")
    raw_data_dir: Path = Path(os.getenv("RAW_DATA_DIR", "data/raw"))

    @property
    def x_api_key(self) -> str:
        if not self.etsy_shared_secret:
            raise ValueError("Missing ETSY_SHARED_SECRET; Etsy v3 x-api-key uses keystring:shared_secret.")
        return f"{self.etsy_api_keystring}:{self.etsy_shared_secret}"

    def validate_etsy(self) -> None:
        if not self.etsy_api_keystring:
            raise ValueError("Missing ETSY_API_KEYSTRING. Copy .env.example to .env and add your Etsy app key.")
