-- Which high-value customers have gone quiet for 90+ days? (subqueries)
WITH per_customer AS (
    SELECT o.customer_id,
           MAX(CASE WHEN o.is_cancelled = 0 THEN o.order_date END) AS last_order,
           SUM(i.quantity * i.unit_price) AS revenue
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.customer_id IS NOT NULL
    GROUP BY o.customer_id
)
SELECT customer_id,
       DATE(last_order) AS last_order,
       CAST(JULIANDAY((SELECT MAX(order_date) FROM orders)) - JULIANDAY(last_order) AS INTEGER) AS days_quiet,
       ROUND(revenue) AS revenue
FROM per_customer
WHERE last_order IS NOT NULL
  AND revenue > (SELECT AVG(revenue) FROM per_customer)
  AND JULIANDAY((SELECT MAX(order_date) FROM orders)) - JULIANDAY(last_order) >= 90
ORDER BY revenue DESC
LIMIT 10;
