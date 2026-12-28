"""Load one daily sales CSV into sales.orders.

Usage: python pipelines/load_daily_sales.py data/samples/sales_2026-12-25.csv
"""
import os
import sys
from datetime import date

import psycopg
from dotenv import load_dotenv

from validation import COLUMNS, read_rows, validate

load_dotenv()
DATABASE_URL = os.getenv("ETL_DATABASE_URL", "postgresql://etl_writer:etl_writer_dev@localhost:5433/retail")

FIELDS = ", ".join(COLUMNS)
MARKS = ", ".join(["%s"] * len(COLUMNS))

UPSERT = f"""
INSERT INTO sales.orders AS o ({FIELDS}) VALUES ({MARKS})
ON CONFLICT (order_code) DO UPDATE SET
    customer_id = excluded.customer_id,
    product_id = excluded.product_id,
    quantity = excluded.quantity,
    total_amount = excluded.total_amount,
    sold_at = excluded.sold_at
WHERE (o.customer_id, o.product_id, o.quantity, o.total_amount, o.sold_at)
  IS DISTINCT FROM
      (excluded.customer_id, excluded.product_id, excluded.quantity, excluded.total_amount, excluded.sold_at)
"""


def load(conn, run_id, rows):
    """Stage, validate and upsert. Return (rows loaded, rows rejected)."""
    conn.execute("TRUNCATE etl.stg_sales")
    for row in rows:
        conn.execute(f"INSERT INTO etl.stg_sales ({FIELDS}) VALUES ({MARKS})", [row[c] for c in COLUMNS])

    prices = dict(conn.execute("SELECT product_id, unit_price FROM sales.products").fetchall())
    customers = {r[0] for r in conn.execute("SELECT customer_id FROM sales.customers").fetchall()}
    valid, rejected = validate(rows, prices, customers, date.today())

    for row, reason in rejected:
        conn.execute(
            f"INSERT INTO etl.rejected_rows (run_id, {FIELDS}, reject_reason) VALUES (%s, {MARKS}, %s)",
            [run_id, *[row[c] for c in COLUMNS], reason],
        )

    loaded = 0
    for order in valid:
        loaded += conn.execute(UPSERT, [order[c] for c in COLUMNS]).rowcount
    return loaded, len(rejected)


def main(path):
    # autocommit: the run log is saved even if the load is rolled back.
    with psycopg.connect(DATABASE_URL, autocommit=True) as conn:
        run_id = conn.execute(
            "INSERT INTO etl.pipeline_runs (pipeline_name, started_at, status) "
            "VALUES ('load_daily_sales', now(), 'running') RETURNING run_id"
        ).fetchone()[0]
        try:
            rows = read_rows(path)
            with conn.transaction():  # all or nothing
                loaded, rejected = load(conn, run_id, rows)
        except Exception as error:
            conn.execute(
                "UPDATE etl.pipeline_runs SET status = 'failed', finished_at = now(), "
                "rows_loaded = 0, error_message = %s WHERE run_id = %s",
                [str(error), run_id],
            )
            print(f"Run {run_id} failed: {error}")
            return 1
        conn.execute(
            "UPDATE etl.pipeline_runs SET status = 'success', finished_at = now(), "
            "rows_read = %s, rows_loaded = %s WHERE run_id = %s",
            [len(rows), loaded, run_id],
        )
        print(f"Run {run_id} success: {len(rows)} read, {loaded} loaded, {rejected} rejected")
        return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python pipelines/load_daily_sales.py <file.csv>")
    sys.exit(main(sys.argv[1]))