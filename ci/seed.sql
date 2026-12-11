-- Small fake data set so the dbt models and tests have something to work on in CI.

INSERT INTO raw.nhs_ae_monthly (period_month, org_code, org_name, parent_org, measure, value)
SELECT m.period_month, o.org_code, o.org_name, o.parent_org, x.measure, x.value
FROM (VALUES (DATE '2026-09-01'), (DATE '2026-10-01')) AS m (period_month)
CROSS JOIN (
    VALUES
        ('R1A', 'TRUST ONE', 'NHS ENGLAND NORTH'),
        ('R1B', 'TRUST TWO', 'NHS ENGLAND SOUTH')
) AS o (org_code, org_name, parent_org)
CROSS JOIN (
    VALUES
        ('A&E attendances Type 1', 1000),
        ('Attendances over 4hrs Type 1', 400),
        ('A&E attendances Type 2', 100),
        ('Attendances over 4hrs Type 2', 10),
        ('A&E attendances Other A&E Department', 200),
        ('Attendances over 4hrs Other Department', 20),
        ('Emergency admissions via A&E - Type 1', 300)
) AS x (measure, value);

INSERT INTO raw.ukhsa_metric
    (metric, geography, stratum, sex, age, metric_date, metric_value)
SELECT
    'COVID-19_testing_PCRcountByDay', 'England', 'default', 'all', 'all',
    d::date, 20000 + extract(day FROM d)::int * 10
FROM generate_series(DATE '2026-11-01', DATE '2026-11-30', INTERVAL '1 day') AS d;
