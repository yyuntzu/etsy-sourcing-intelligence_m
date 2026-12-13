install:
	python3 -m pip install -r requirements.txt
collect:
	PYTHONPATH=. python3 -m src.etsy_sourcing.collector --config config/queries.yaml
gcs:
	PYTHONPATH=. python3 -m src.etsy_sourcing.gcs_loader --local-dir etsy-data/raw
bq:
	PYTHONPATH=. python3 -m src.etsy_sourcing.bq_loader --local-dir etsy-data/raw
dbt:
	cd dbt && dbt run --profiles-dir . --select +mart_looker_studio_gtm
dbt-test:
	cd dbt && dbt test --profiles-dir . --select mart_looker_studio_gtm
test:
	python3 -m pytest -q tests
