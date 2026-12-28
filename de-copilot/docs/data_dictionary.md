# Data dictionary

## sales.customers
customer_id (PK), full_name, email (should be unique ignoring case and spaces), city, created_at.

## sales.products
product_id (PK), name, category, unit_price (list price, ARS).

## sales.orders
sale_id (technical PK), order_code (business key, should be unique), customer_id, product_id,
quantity (greater than 0), total_amount (quantity * unit_price, ARS), sold_at (cannot be in the future).

## etl.pipeline_runs
run_id, pipeline_name, started_at, finished_at, status (success or failed), rows_read, rows_loaded, error_message.
