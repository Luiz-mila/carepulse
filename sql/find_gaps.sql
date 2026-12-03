-- Find periods when no metrics were collected
SELECT
    (previous_at AT TIME ZONE 'Europe/Paris')::timestamp(0)  AS stopped_at,
    (collected_at AT TIME ZONE 'Europe/Paris')::timestamp(0) AS resumed_at,
    (collected_at - previous_at)::interval(0)                AS gap
FROM (
    SELECT
        collected_at,
        LAG(collected_at) OVER (ORDER BY collected_at) AS previous_at
    FROM ops.system_metrics
) AS readings
WHERE collected_at - previous_at > INTERVAL '30 seconds'
ORDER BY collected_at;
