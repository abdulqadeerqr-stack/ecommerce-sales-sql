-- How much is lost to cancellations and returns? (conditional aggregation)
SELECT ROUND(SUM(CASE WHEN o.is_cancelled = 0 THEN i.quantity * i.unit_price END)) AS gross_revenue,
       ROUND(-SUM(CASE WHEN o.is_cancelled = 1 THEN i.quantity * i.unit_price END)) AS cancelled,
       ROUND(SUM(i.quantity * i.unit_price)) AS net_revenue,
       ROUND(-100.0 * SUM(CASE WHEN o.is_cancelled = 1 THEN i.quantity * i.unit_price END)
             / SUM(CASE WHEN o.is_cancelled = 0 THEN i.quantity * i.unit_price END), 1) AS cancelled_pct
FROM orders o
JOIN order_items i ON i.order_id = o.order_id;
