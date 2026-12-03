-- 02_rfm_metrics.sql : Recency / Frequency / Monetary per customer + 1-5 scores
-- Snapshot date = day after the last transaction in the data (standard RFM practice).

DROP TABLE IF EXISTS rfm_metrics;

CREATE TABLE rfm_metrics AS
WITH snapshot AS (
    SELECT DATE_ADD(MAX(InvoiceDate), INTERVAL 1 DAY) AS snapshot_date
    FROM transactions
)
SELECT
    t.CustomerID,
    MAX(t.Country)                                   AS Country,
    DATEDIFF(s.snapshot_date, MAX(t.InvoiceDate))    AS Recency,    -- days since last purchase
    COUNT(DISTINCT t.InvoiceNo)                      AS Frequency,  -- number of orders
    ROUND(SUM(t.TotalPrice), 2)                      AS Monetary    -- total spend
FROM transactions t
CROSS JOIN snapshot s
GROUP BY t.CustomerID, s.snapshot_date;

DROP TABLE IF EXISTS rfm_scores;

-- NTILE(5) splits customers into 5 equal groups. 5 = best.
-- Recency: fewer days is better, so order DESC (largest days -> group 1).
CREATE TABLE rfm_scores AS
SELECT
    CustomerID,
    Country,
    Recency,
    Frequency,
    Monetary,
    NTILE(5) OVER (ORDER BY Recency DESC,   CustomerID) AS R_Score,
    NTILE(5) OVER (ORDER BY Frequency ASC,  CustomerID) AS F_Score,
    NTILE(5) OVER (ORDER BY Monetary ASC,   CustomerID) AS M_Score
FROM rfm_metrics;
