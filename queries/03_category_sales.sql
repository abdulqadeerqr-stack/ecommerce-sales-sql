-- What share of revenue does each category bring in? (window total over groups)
SELECT p.category,
       COUNT(DISTINCT p.product_id) AS products,
       ROUND(SUM(i.quantity * i.unit_price)) AS revenue,
       ROUND(100.0 * SUM(i.quantity * i.unit_price)
             / SUM(SUM(i.quantity * i.unit_price)) OVER (), 1) AS share_pct
FROM order_items i
JOIN products p ON p.product_id = i.product_id
GROUP BY p.category
ORDER BY revenue DESC;
