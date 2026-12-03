CREATE OR REPLACE VIEW ops.data_freshness AS
SELECT
    source,
    newest_data_day,
    current_date - newest_data_day                             AS data_age_days,
    last_load_at,
    round(extract(epoch FROM now() - last_load_at) / 3600, 1)  AS hours_since_load
FROM (
    SELECT
        'System metrics'                AS source,
        max(collected_at)::date         AS newest_data_day,
        max(collected_at)               AS last_load_at
    FROM ops.system_metrics
    UNION ALL
    SELECT
        'NHS A&E (monthly)',
        (max(period_month) + INTERVAL '1 month')::date - 1,
        max(loaded_at)
    FROM raw.nhs_ae_monthly
    UNION ALL
    SELECT
        'UKHSA COVID-19 PCR tests',
        max(metric_date),
        max(loaded_at)
    FROM raw.ukhsa_metric
) AS sources;
