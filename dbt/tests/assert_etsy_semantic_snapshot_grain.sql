-- The semantic entity must stay unique and the dashboard flags must count
-- exactly one representative per dated segment across all currencies.
with snapshots as (
    select collection_date, listing_id, segment_key, is_segment_representative
    from {{ ref('mart_looker_studio_gtm') }}
)

select
    'duplicate_listing_snapshot' as violation,
    concat(cast(collection_date as string), '|', cast(listing_id as string)) as row_key
from snapshots
group by collection_date, listing_id
having count(*) > 1

union all

select
    'invalid_segment_representative' as violation,
    segment_key as row_key
from snapshots
group by segment_key
having countif(is_segment_representative) != 1
