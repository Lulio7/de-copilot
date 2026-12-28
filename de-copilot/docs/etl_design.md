# ETL design: load_daily_sales

## Goal
Load one CSV of daily sales into sales.orders, rejecting bad rows and logging every run.

## Input
File: sales_YYYY-MM-DD.csv (UTF-8, comma separated, with header)

| Column | Type | Example |
|---|---|---|
| order_code | text | ORD-03001 |
| customer_id | integer | 15 |
| product_id | integer | 7 |
| quantity | integer | 2 |
| total_amount | numeric | 9000.00 |
| sold_at | date (YYYY-MM-DD) | 2026-12-28 |

sale_id is not in the file: the database generates it.

## File-level checks (the whole run fails)
- File missing or empty.
- A required column is missing or an unexpected column appears.

## Row-level validations (the row goes to etl.rejected_rows)
| Rule | Reject reason |
|---|---|
| All fields present and with a valid type | invalid_format |
| quantity > 0 | non_positive_quantity |
| product_id exists | unknown_product |
| customer_id exists | unknown_customer |
| total_amount = quantity * unit_price | inconsistent_total |
| sold_at is not in the future | future_date |
| order_code appears once in the file | duplicate_in_file |

If an order_code is repeated in a file, all its rows are rejected.

## Existing order_code
- Same data: ignore.
- Different data: update (treated as a correction from the source).

## Reruns
Loading the same file twice leaves sales.orders unchanged.
Each execution is still logged in etl.pipeline_runs.

## Flow
1. Create a run in etl.pipeline_runs (status = running).
2. Load the raw file into a staging table, all columns as text.
3. Validate and move bad rows to etl.rejected_rows.
4. Upsert valid rows into sales.orders.
5. Update the run: status, rows_read, rows_loaded, error_message.

Steps 2 to 4 run in one transaction.

## Staging approach
- The raw file is loaded into etl.stg_sales with all columns as text.
- Types are checked and converted only after loading.
- A bad row never blocks the valid ones.
- Rejected rows keep their original values and a reject reason.
- The staging table is emptied at the start of each run.

## Required database changes
- Remove existing duplicate order_code values, then add a unique index.
- Auto-generate sale_id and run_id.
- Create the staging and rejected rows tables.
- Create a pipeline user with write access.

## Known limitations
- Reloading an older file can overwrite a newer correction.