-- How many customers come back, and what are they worth? (CTE + CASE)
WITH per_customer AS (
    SELECT o.customer_id,
           COUNT(DISTINCT CASE WHEN o.is_cancelled = 0 THEN o.order_id END) AS orders,
           SUM(i.quantity * i.unit_price) AS revenue
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.customer_id IS NOT NULL
    GROUP BY o.customer_id
)
SELECT CASE WHEN orders = 1 THEN '1 order'
            WHEN orders <= 5 THEN '2-5 orders'
            ELSE '6+ orders' END AS customer_type,
       COUNT(*) AS customers,
       ROUND(SUM(revenue)) AS revenue,
       ROUND(AVG(revenue)) AS revenue_per_customer
FROM per_customer
WHERE orders > 0
GROUP BY customer_type
ORDER BY customer_type;
