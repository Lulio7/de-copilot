-- Copilot user: read-only. Password for local development only.
CREATE ROLE copilot_ro LOGIN PASSWORD 'copilot_ro_dev';
GRANT CONNECT ON DATABASE retail TO copilot_ro;
GRANT USAGE ON SCHEMA sales, etl TO copilot_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA sales, etl TO copilot_ro;
ALTER ROLE copilot_ro SET default_transaction_read_only = on;
ALTER ROLE copilot_ro SET statement_timeout = '10s';
