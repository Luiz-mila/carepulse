select
    metric,
    metric_date,
    metric_value,
    -- The API flag was false for every row we loaded, yet the newest days are revised
    -- upwards later. So the last 7 days of each metric also count as provisional.
    (
        in_reporting_delay_period
        or metric_date > max(metric_date) over (partition by metric) - 7
    )                            as is_provisional,
    loaded_at
from {{ source('raw', 'ukhsa_metric') }}
