select
    period_month,
    org_code                                                                     as provider_code,
    sum(value) filter (where measure = 'a_e_attendances_type_1')                 as attendances_type_1,
    sum(value) filter (where measure = 'attendances_over_4hrs_type_1')           as over_4hrs_type_1,
    sum(value) filter (where measure = 'a_e_attendances_type_2')                 as attendances_type_2,
    sum(value) filter (where measure = 'attendances_over_4hrs_type_2')           as over_4hrs_type_2,
    sum(value) filter (where measure = 'a_e_attendances_other_a_e_department')   as attendances_other,
    sum(value) filter (where measure = 'attendances_over_4hrs_other_department') as over_4hrs_other,
    sum(value) filter (where measure = 'emergency_admissions_via_a_e_type_1')    as emergency_admissions_type_1
from {{ ref('stg_nhs_ae_monthly') }}
group by period_month, org_code
