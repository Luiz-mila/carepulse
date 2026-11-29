CREATE SCHEMA IF NOT EXISTS ops;

CREATE TABLE IF NOT EXISTS ops.system_metrics (
    collected_at   TIMESTAMPTZ   PRIMARY KEY,
    cpu_percent    NUMERIC(5,1)  NOT NULL CHECK (cpu_percent BETWEEN 0 AND 100),
    ram_percent    NUMERIC(5,1)  NOT NULL CHECK (ram_percent BETWEEN 0 AND 100),
    disk_percent   NUMERIC(5,1)  NOT NULL CHECK (disk_percent BETWEEN 0 AND 100),
    temperature_c  NUMERIC(5,1),
    process_count  INTEGER       NOT NULL,
    download_kb_s  NUMERIC(10,1) NOT NULL,
    upload_kb_s    NUMERIC(10,1) NOT NULL
);