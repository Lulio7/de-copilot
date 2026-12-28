-- Reference checks. Try writing them yourself before reading these.
SELECT 'duplicate_customer_email' AS check_name, count(*) AS cases FROM (
  SELECT lower(trim(email)) FROM sales.customers WHERE email IS NOT NULL
  GROUP BY 1 HAVING count(*) > 1) d
UNION ALL SELECT 'missing_email', count(*) FROM sales.customers WHERE email IS NULL
UNION ALL SELECT 'invalid_email', count(*) FROM sales.customers WHERE email NOT LIKE '%_@_%._%'
UNION ALL SELECT 'duplicate_orders', count(*) FROM (
  SELECT order_code FROM sales.orders GROUP BY 1 HAVING count(*) > 1) d
UNION ALL SELECT 'non_positive_quantity', count(*) FROM sales.orders WHERE quantity <= 0
UNION ALL SELECT 'orphan_product', count(*) FROM sales.orders o
  WHERE NOT EXISTS (SELECT 1 FROM sales.products p WHERE p.product_id = o.product_id)
UNION ALL SELECT 'inconsistent_total', count(*) FROM sales.orders o
  JOIN sales.products p USING (product_id) WHERE o.total_amount <> o.quantity * p.unit_price
UNION ALL SELECT 'future_date', count(*) FROM sales.orders WHERE sold_at > current_date;
