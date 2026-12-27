-- How much revenue comes from the best 10% of customers? (NTILE)
WITH spend AS (
    SELECT o.customer_id, SUM(i.quantity * i.unit_price) AS revenue
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.customer_id IS NOT NULL
    GROUP BY o.customer_id
),
ranked AS (
    SELECT revenue, NTILE(10) OVER (ORDER BY revenue DESC) AS tenth FROM spend
)
SELECT tenth,
       COUNT(*) AS customers,
       ROUND(SUM(revenue)) AS revenue,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM spend), 1) AS share_pct
FROM ranked
GROUP BY tenth
ORDER BY tenth;
