select
    metric,
    metric_date,
    metric_value,
    in_reporting_delay_period    as is_provisional,
    loaded_at
from {{ source('raw', 'ukhsa_metric') }}
