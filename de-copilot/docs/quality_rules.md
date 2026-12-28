# Data quality rules

| Rule | Severity |
|---|---|
| order_code is unique | High |
| Every product_id and customer_id in orders exists in its table | High |
| quantity > 0 | High |
| total_amount = quantity * unit_price | Medium |
| sold_at is not in the future | Medium |
| email is present, well formed and unique (normalized) | Medium |
