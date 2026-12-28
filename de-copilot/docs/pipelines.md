# load_daily_sales pipeline
Daily load (06:00) of sales into sales.orders. Current state: the history in etl.pipeline_runs is simulated;
the real pipeline is built in stage 2.

| Error | Likely cause | Action |
|---|---|---|
| duplicate key ... order_code | Reprocessing without idempotency | Upsert by order_code |
| invalid input syntax for type date | Malformed date in the source | Validate and send the row to rejects |
| column ... does not exist | Source schema change | Compare the column contract |
| Connection timed out | Network or database unavailable | Retry with backoff |
