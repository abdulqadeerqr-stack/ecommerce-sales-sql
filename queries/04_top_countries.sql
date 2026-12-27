-- Which markets outside the UK are largest, and how big is an order there?
SELECT o.country,
       COUNT(DISTINCT CASE WHEN o.is_cancelled = 0 THEN o.order_id END) AS orders,
       ROUND(SUM(i.quantity * i.unit_price)) AS revenue,
       ROUND(SUM(i.quantity * i.unit_price) / COUNT(DISTINCT CASE WHEN o.is_cancelled = 0 THEN o.order_id END)) AS revenue_per_order
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
WHERE o.country <> 'United Kingdom'
GROUP BY o.country
ORDER BY revenue DESC
LIMIT 10;
