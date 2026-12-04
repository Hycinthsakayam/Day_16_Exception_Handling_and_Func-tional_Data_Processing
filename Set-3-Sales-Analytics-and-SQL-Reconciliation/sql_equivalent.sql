-- SQL Server equivalent for the category revenue comparison.
-- Run against the same accepted rows (exclude rows with missing/invalid price).
SELECT
    category,
    SUM(price * quantity) AS total_revenue
FROM dbo.Sales
WHERE price IS NOT NULL
GROUP BY category
ORDER BY category;
