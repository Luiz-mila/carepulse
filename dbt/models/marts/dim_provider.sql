select distinct on (org_code)
    org_code      as provider_code,
    org_name      as provider_name,
    parent_org
from {{ ref('stg_nhs_ae_monthly') }}
order by org_code, period_month desc
