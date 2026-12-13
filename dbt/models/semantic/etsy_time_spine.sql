{{ config(materialized='view') }}

with snapshot_bounds as (
    select min(collection_date) as first_date, max(collection_date) as last_date
    from {{ ref('mart_looker_studio_gtm') }}
)

select date_day
from snapshot_bounds
cross join unnest(generate_date_array(first_date, last_date)) as date_day
