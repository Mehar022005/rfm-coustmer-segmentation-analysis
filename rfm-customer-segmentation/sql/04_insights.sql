-- 04_insights.sql : business questions. Each query is tagged with "-- name: <id>"
-- and is executed by src/analysis.py (results are exported to outputs/tables/).

-- name: kpi_summary
SELECT
    COUNT(*)                          AS total_customers,
    ROUND(SUM(Monetary), 2)           AS total_revenue,
    ROUND(AVG(Monetary), 2)           AS avg_customer_spend,
    ROUND(AVG(Frequency), 2)          AS avg_orders_per_customer,
    ROUND(AVG(Recency), 1)            AS avg_recency_days
FROM rfm_segments;

-- name: top10_customers
SELECT CustomerID, Country, Segment, Frequency, Monetary,
       DENSE_RANK() OVER (ORDER BY Monetary DESC) AS revenue_rank
FROM rfm_segments
ORDER BY Monetary DESC
LIMIT 10;

-- name: segment_summary
SELECT
    Segment,
    COUNT(*)                                                       AS customers,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)               AS pct_customers,
    ROUND(AVG(Recency), 1)                                         AS avg_recency,
    ROUND(AVG(Frequency), 1)                                       AS avg_frequency,
    ROUND(AVG(Monetary), 2)                                        AS avg_monetary,
    ROUND(SUM(Monetary), 2)                                        AS revenue,
    ROUND(100 * SUM(Monetary) / SUM(SUM(Monetary)) OVER (), 2)     AS pct_revenue
FROM rfm_segments
GROUP BY Segment
ORDER BY revenue DESC;

-- name: at_risk_customers
-- Previously valuable customers who have gone quiet: top 50 by lifetime spend
SELECT CustomerID, Country, Recency, Frequency, Monetary, RFM_Code
FROM rfm_segments
WHERE Segment = 'At Risk'
ORDER BY Monetary DESC
LIMIT 50;

-- name: purchase_frequency_distribution
SELECT
    CASE
        WHEN Frequency = 1               THEN '1 order'
        WHEN Frequency BETWEEN 2 AND 3   THEN '2-3 orders'
        WHEN Frequency BETWEEN 4 AND 6   THEN '4-6 orders'
        WHEN Frequency BETWEEN 7 AND 10  THEN '7-10 orders'
        ELSE '11+ orders'
    END AS frequency_band,
    COUNT(*)                   AS customers,
    ROUND(SUM(Monetary), 2)    AS revenue
FROM rfm_segments
GROUP BY frequency_band
ORDER BY MIN(Frequency);

-- name: top_customers_per_country
-- Window function: rank customers inside each country, keep top 3
SELECT Country, CustomerID, Segment, Monetary, country_rank
FROM (
    SELECT Country, CustomerID, Segment, Monetary,
           RANK() OVER (PARTITION BY Country ORDER BY Monetary DESC) AS country_rank
    FROM rfm_segments
) ranked
WHERE country_rank <= 3
ORDER BY Country, country_rank;

-- name: country_segment_overview
-- LEFT JOIN: every country is listed, even if it has no At Risk customers
SELECT
    c.Country,
    c.customers,
    ROUND(c.revenue, 2)               AS revenue,
    COALESCE(r.at_risk_customers, 0)  AS at_risk_customers
FROM (
    SELECT Country, COUNT(*) AS customers, SUM(Monetary) AS revenue
    FROM rfm_segments
    GROUP BY Country
) c
LEFT JOIN (
    SELECT Country, COUNT(*) AS at_risk_customers
    FROM rfm_segments
    WHERE Segment = 'At Risk'
    GROUP BY Country
) r ON r.Country = c.Country
ORDER BY c.revenue DESC;

-- name: top_products_by_champions
-- INNER JOIN transactions <-> segments: what do the best customers buy?
SELECT t.StockCode, t.Description,
       SUM(t.Quantity)            AS units_sold,
       ROUND(SUM(t.TotalPrice),2) AS revenue
FROM transactions t
INNER JOIN rfm_segments s ON s.CustomerID = t.CustomerID
WHERE s.Segment = 'Champions'
GROUP BY t.StockCode, t.Description
ORDER BY revenue DESC
LIMIT 10;

-- name: repeat_customers_above_average
-- Subquery + HAVING: customers with 2+ orders AND spend above the overall average
SELECT CustomerID, Country, Segment, Frequency, Monetary
FROM rfm_segments
WHERE Monetary > (SELECT AVG(Monetary) FROM rfm_segments)
  AND Frequency >= 2
ORDER BY Monetary DESC
LIMIT 50;

-- name: monthly_revenue
SELECT DATE_FORMAT(InvoiceDate, '%Y-%m')   AS month,
       COUNT(DISTINCT InvoiceNo)           AS orders,
       COUNT(DISTINCT CustomerID)          AS active_customers,
       ROUND(SUM(TotalPrice), 2)           AS revenue
FROM transactions
GROUP BY DATE_FORMAT(InvoiceDate, '%Y-%m')
ORDER BY month;

-- name: customers_by_segment_with_pareto
-- CTE + cumulative window: what share of revenue comes from the top customers?
WITH ranked AS (
    SELECT CustomerID, Monetary,
           ROW_NUMBER() OVER (ORDER BY Monetary DESC) AS rn,
           SUM(Monetary)  OVER (ORDER BY Monetary DESC, CustomerID) AS cum_revenue,
           SUM(Monetary)  OVER ()                     AS total_revenue,
           COUNT(*)       OVER ()                     AS n_customers
    FROM rfm_segments
)
SELECT
    ROUND(100 * rn / n_customers, 0)            AS pct_of_customers_bucket,
    MAX(ROUND(100 * cum_revenue / total_revenue, 1)) AS cumulative_pct_revenue
FROM ranked
WHERE rn IN (
    SELECT CEIL(n_customers * p) FROM (SELECT MAX(n_customers) AS n_customers FROM ranked) x
    CROSS JOIN (SELECT 0.10 AS p UNION ALL SELECT 0.20 UNION ALL SELECT 0.50) pp
)
GROUP BY pct_of_customers_bucket
ORDER BY pct_of_customers_bucket;
