# load_daily_sales pipeline
Daily load of sales into sales.orders, implemented in pipelines/load_daily_sales.py.
Runs 1 to 30 in etl.pipeline_runs are simulated history; later runs are real.

| Error | Likely cause | Action |
|---|---|---|
| duplicate key ... order_code | Reprocessing without idempotency | Upsert by order_code |
| invalid input syntax for type date | Malformed date in the source | Validate and send the row to rejects |
| column ... does not exist | Source schema change | Compare the column contract |
| Connection timed out | Network or database unavailable | Retry with backoff |
