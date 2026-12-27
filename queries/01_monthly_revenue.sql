-- How does net revenue change month to month? (CTE + LAG window function)
-- December 2011 stops on the 9th, so its drop is not a real fall in sales.
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS month,
           SUM(i.quantity * i.unit_price)  AS revenue,
           COUNT(DISTINCT CASE WHEN o.is_cancelled = 0 THEN o.order_id END) AS orders
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    GROUP BY month
)
SELECT month,
       ROUND(revenue) AS revenue,
       orders,
       ROUND(100.0 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 1) AS growth_pct
FROM monthly
ORDER BY month;
