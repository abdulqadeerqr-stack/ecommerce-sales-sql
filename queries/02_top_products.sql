-- Which ten products earn the most, after cancellations? (JOIN + RANK)
SELECT RANK() OVER (ORDER BY SUM(i.quantity * i.unit_price) DESC) AS position,
       p.name,
       SUM(i.quantity) AS units,
       ROUND(SUM(i.quantity * i.unit_price)) AS revenue
FROM order_items i
JOIN products p ON p.product_id = i.product_id
GROUP BY p.product_id
ORDER BY position
LIMIT 10;
