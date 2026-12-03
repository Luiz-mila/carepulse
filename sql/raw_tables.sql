CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.nhs_ae_monthly (
    period_month  DATE         NOT NULL,
    org_code      TEXT         NOT NULL,
    org_name      TEXT         NOT NULL,
    parent_org    TEXT,
    measure       TEXT         NOT NULL,
    value         INTEGER      NOT NULL CHECK (value >= 0),
    loaded_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    PRIMARY KEY (period_month, org_code, measure)
);

CREATE TABLE IF NOT EXISTS raw.ukhsa_metric (
    metric                     TEXT         NOT NULL,
    geography                  TEXT         NOT NULL,
    stratum                    TEXT         NOT NULL,
    sex                        TEXT         NOT NULL,
    age                        TEXT         NOT NULL,
    metric_date                DATE         NOT NULL,
    metric_value               NUMERIC,
    in_reporting_delay_period  BOOLEAN      NOT NULL DEFAULT false,
    loaded_at                  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    PRIMARY KEY (metric, geography, stratum, sex, age, metric_date)
);
