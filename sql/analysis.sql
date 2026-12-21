-- 48. Total sales revenue
SELECT ROUND(SUM(net_sales), 2) AS total_sales_revenue
FROM Fact_Sales;

-- 49. Total number of sales transactions
SELECT COUNT(DISTINCT transaction_id) AS total_transactions
FROM Fact_Sales;

-- 50. Top 10 best-selling products by quantity sold
SELECT p.product_id, p.product_name, SUM(f.quantity) AS total_qty_sold
FROM Fact_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY total_qty_sold DESC
LIMIT 10;

-- 51. Top 5 customers by total purchase value
SELECT c.customer_id, c.customer_name, ROUND(SUM(f.net_sales), 2) AS total_purchase_value
FROM Fact_Sales f
JOIN Dim_Customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
ORDER BY total_purchase_value DESC
LIMIT 5;

-- 52. Monthly sales revenue
SELECT d.year, d.month, d.month_name, ROUND(SUM(f.net_sales), 2) AS monthly_revenue
FROM Fact_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 53. Store with highest sales revenue
SELECT s.store_id, s.store_name, ROUND(SUM(f.net_sales), 2) AS total_revenue
FROM Fact_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
GROUP BY s.store_id, s.store_name
ORDER BY total_revenue DESC
LIMIT 1;

-- 54. Category-wise sales revenue
SELECT p.category, ROUND(SUM(f.net_sales), 2) AS category_revenue
FROM Fact_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY category_revenue DESC;

-- 55. Average transaction value
SELECT ROUND(AVG(net_sales), 2) AS avg_transaction_value
FROM Fact_Sales;

-- 56. Customers who have not made any purchases
SELECT c.customer_id, c.customer_name, c.city
FROM Dim_Customer c
LEFT JOIN Fact_Sales f ON c.customer_id = f.customer_id
WHERE f.transaction_id IS NULL;

-- 57. Products that have never been sold
SELECT p.product_id, p.product_name, p.category
FROM Dim_Product p
LEFT JOIN Fact_Sales f ON p.product_id = f.product_id
WHERE f.transaction_id IS NULL;

-- 58. Total discount provided by each store
SELECT s.store_id, s.store_name, ROUND(SUM(f.discount), 2) AS total_discount
FROM Fact_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
GROUP BY s.store_id, s.store_name
ORDER BY total_discount DESC;

-- 59. Highest-revenue month
SELECT d.year, d.month, d.month_name, ROUND(SUM(f.net_sales), 2) AS revenue
FROM Fact_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY revenue DESC
LIMIT 1;

-- 60. Percentage contribution of each category to total revenue
SELECT p.category,
       ROUND(SUM(f.net_sales), 2) AS category_revenue,
       ROUND(100.0 * SUM(f.net_sales) / (SELECT SUM(net_sales) FROM Fact_Sales), 2) AS pct_contribution
FROM Fact_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY pct_contribution DESC;

-- 61. Rank stores based on total sales revenue using window function
SELECT s.store_id,
       s.store_name,
       ROUND(SUM(f.net_sales), 2) AS total_revenue,
       DENSE_RANK() OVER (ORDER BY SUM(f.net_sales) DESC) AS revenue_rank
FROM Fact_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
GROUP BY s.store_id, s.store_name
ORDER BY revenue_rank;

-- 62. Customers whose total purchase value exceeds average customer purchase value
WITH customer_totals AS (
    SELECT c.customer_id, c.customer_name, SUM(f.net_sales) AS total_spend
    FROM Fact_Sales f
    JOIN Dim_Customer c ON f.customer_id = c.customer_id
    GROUP BY c.customer_id, c.customer_name
)
SELECT customer_id, customer_name, ROUND(total_spend, 2) AS total_spend
FROM customer_totals
WHERE total_spend > (SELECT AVG(total_spend) FROM customer_totals)
ORDER BY total_spend DESC;
