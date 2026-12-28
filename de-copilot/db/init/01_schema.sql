-- No FKs or CHECKs on purpose: this simulates a raw layer with quality issues.
CREATE SCHEMA sales;
CREATE SCHEMA etl;

CREATE TABLE sales.customers (
    customer_id integer PRIMARY KEY,
    full_name   text NOT NULL,
    email       text,
    city        text,
    created_at  date NOT NULL
);
CREATE TABLE sales.products (
    product_id integer PRIMARY KEY,
    name       text NOT NULL,
    category   text NOT NULL,
    unit_price numeric(12,2) NOT NULL
);
CREATE TABLE sales.orders (
    sale_id      integer PRIMARY KEY,
    order_code   text NOT NULL,
    customer_id  integer NOT NULL,
    product_id   integer NOT NULL,
    quantity     integer NOT NULL,
    total_amount numeric(14,2) NOT NULL,
    sold_at      date NOT NULL
);
CREATE TABLE etl.pipeline_runs (
    run_id        integer PRIMARY KEY,
    pipeline_name text NOT NULL,
    started_at    timestamp NOT NULL,
    finished_at   timestamp,
    status        text NOT NULL,
    rows_read     integer,
    rows_loaded   integer,
    error_message text
);

COMMENT ON TABLE sales.customers IS 'Customers. Each customer should have a single record per email.';
COMMENT ON TABLE sales.products IS 'Product catalog with the current list price.';
COMMENT ON TABLE sales.orders IS 'Sales: one row per order (one product per order).';
COMMENT ON COLUMN sales.orders.order_code IS 'Business order code. Should be unique.';
COMMENT ON COLUMN sales.orders.total_amount IS 'quantity * unit_price, in ARS.';
COMMENT ON TABLE etl.pipeline_runs IS 'Pipeline execution history.';
