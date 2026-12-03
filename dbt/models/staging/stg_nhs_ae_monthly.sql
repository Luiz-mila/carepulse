select
    period_month,
    org_code,
    trim(org_name)                  as org_name,
    nullif(trim(parent_org), '')    as parent_org,
    trim(both '_' from
        lower(regexp_replace(measure, '[^a-zA-Z0-9]+', '_', 'g'))
    )                               as measure,
    value,
    loaded_at
from {{ source('raw', 'nhs_ae_monthly') }}
