-- =========================
-- ONLINE RETAIL ANALYSIS
-- Table/View to use: online_retail_clean
-- =========================

-- 1) Overall KPIs
SELECT
  ROUND(SUM(Revenue), 2) AS total_revenue,
  COUNT(DISTINCT InvoiceNo) AS total_orders,
  COUNT(DISTINCT CustomerID) AS total_customers,
  ROUND(SUM(Revenue) * 1.0 / COUNT(DISTINCT InvoiceNo), 2) AS avg_order_value
FROM online_retail_clean;


-- 2) Monthly trend: revenue, orders, customers, AOV
SELECT
  InvoiceMonth,
  ROUND(SUM(Revenue), 2) AS monthly_revenue,
  COUNT(DISTINCT InvoiceNo) AS orders,
  COUNT(DISTINCT CustomerID) AS customers,
  ROUND(SUM(Revenue) * 1.0 / COUNT(DISTINCT InvoiceNo), 2) AS aov
FROM online_retail_clean
GROUP BY InvoiceMonth
ORDER BY InvoiceMonth;


-- 3) Top 10 products by revenue
SELECT
  Description,
  ROUND(SUM(Revenue), 2) AS total_revenue,
  SUM(Quantity) AS total_units
FROM online_retail_clean
GROUP BY Description
ORDER BY total_revenue DESC
LIMIT 10;


-- 4) Top 10 customers by revenue
SELECT
  CustomerID,
  ROUND(SUM(Revenue), 2) AS total_revenue,
  COUNT(DISTINCT InvoiceNo) AS orders,
  ROUND(SUM(Revenue) * 1.0 / COUNT(DISTINCT InvoiceNo), 2) AS aov
FROM online_retail_clean
GROUP BY CustomerID
ORDER BY total_revenue DESC
LIMIT 10;


-- 5) Repeat vs One-time customers
WITH customer_orders AS (
  SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS order_count
  FROM online_retail_clean
  GROUP BY CustomerID
)
SELECT
  CASE WHEN order_count >= 2 THEN 'Repeat' ELSE 'One-time' END AS customer_type,
  COUNT(*) AS customers
FROM customer_orders
GROUP BY customer_type;


-- 6) Repeat rate as a single number
WITH customer_orders AS (
  SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS order_count
  FROM online_retail_clean
  GROUP BY CustomerID
)
SELECT
  ROUND(
    SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) * 1.0 / COUNT(*)
  , 4) AS repeat_rate
FROM customer_orders;


-- 7) Revenue concentration: Top 10 customers share of revenue
WITH customer_rev AS (
  SELECT CustomerID, SUM(Revenue) AS revenue
  FROM online_retail_clean
  GROUP BY CustomerID
),
ranked AS (
  SELECT
    CustomerID,
    revenue,
    ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rn,
    SUM(revenue) OVER () AS total_rev
  FROM customer_rev
)
SELECT
  'Top 10 customers' AS segment,
  ROUND(SUM(revenue), 2) AS segment_revenue,
  ROUND(SUM(revenue) * 100.0 / MAX(total_rev), 2) AS pct_of_total_revenue
FROM ranked
WHERE rn <= 10;
