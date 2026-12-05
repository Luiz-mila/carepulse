select
    period_month,
    provider_code,
    count(*) as row_count
from {{ ref('fct_ae_monthly') }}
group by period_month, provider_code
having count(*) > 1
