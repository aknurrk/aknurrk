-- One customer belongs to one acquisition cohort, even in later months.
-- Age zero means first seen in this file. All values are gross GBP in pence.
WITH months AS (
    SELECT date(cohort, '+' || age || ' months') AS month,
           SUM(active) AS buyers,
           SUM(CASE WHEN age = 0 THEN active ELSE 0 END) AS first_buyers,
           SUM(pence) AS sales,
           SUM(CASE WHEN age = 0 THEN pence ELSE 0 END) AS first_sales,
           SUM(CASE WHEN age > 0 THEN pence ELSE 0 END) AS repeat_sales
    FROM monthly GROUP BY 1
)
SELECT *,
       sales - LAG(sales) OVER w AS change,
       first_sales - LAG(first_sales) OVER w AS first_change,
       repeat_sales - LAG(repeat_sales) OVER w AS repeat_change
FROM months WINDOW w AS (ORDER BY month)
ORDER BY month;
