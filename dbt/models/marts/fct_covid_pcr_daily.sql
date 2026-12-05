select
    metric_date,
    metric_value                                    as pcr_tests,
    round(avg(metric_value) over (
        order by metric_date
        rows between 6 preceding and current row
    ), 1)                                           as pcr_tests_7d_avg,
    is_provisional
from {{ ref('stg_ukhsa_metric') }}
