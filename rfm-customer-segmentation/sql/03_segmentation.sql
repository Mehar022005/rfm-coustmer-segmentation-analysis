-- 03_segmentation.sql : map R/F/M scores to the 7 business segments
-- CASE is evaluated top-down, so the order of rules matters.

DROP TABLE IF EXISTS rfm_segments;

CREATE TABLE rfm_segments AS
SELECT
    CustomerID,
    Country,
    Recency,
    Frequency,
    Monetary,
    R_Score,
    F_Score,
    M_Score,
    CONCAT(R_Score, F_Score, M_Score) AS RFM_Code,
    R_Score + F_Score + M_Score       AS RFM_Total,
    CASE
        WHEN R_Score >= 4 AND F_Score >= 4 AND M_Score >= 4 THEN 'Champions'
        WHEN R_Score >= 3 AND F_Score >= 4                  THEN 'Loyal Customers'
        WHEN R_Score >= 4 AND F_Score = 1                   THEN 'New Customers'
        WHEN R_Score >= 3 AND F_Score <= 3                  THEN 'Potential Loyalists'
        WHEN R_Score <= 2 AND F_Score >= 3                  THEN 'At Risk'
        WHEN R_Score = 1  AND F_Score <= 2                  THEN 'Lost Customers'
        ELSE                                                     'Hibernating'
    END AS Segment
FROM rfm_scores;
