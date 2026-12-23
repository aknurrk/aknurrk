-- One row per acquisition month and month of customer age.
WITH monthly AS (
 SELECT customer, date(purchased,'start of month') AS m, SUM(cents) AS revenue
 FROM orders WHERE status='paid' GROUP BY customer,m
), acquired AS (
 SELECT *, MIN(m) OVER (PARTITION BY customer) AS cohort FROM monthly
), sizes AS (
 SELECT cohort, COUNT(*) AS users FROM acquired WHERE m=cohort GROUP BY cohort
), ages(age) AS (VALUES(0),(1),(2),(3),(4),(5)),
grid AS (
 SELECT *,date(cohort,'+'||age||' months') AS target FROM sizes CROSS JOIN ages
)
SELECT g.cohort, age, users, COUNT(a.customer) AS active,
 ROUND(100.0*COUNT(a.customer)/users,1) AS retention_pct,
 COALESCE(SUM(revenue),0)/100.0 AS revenue_usd
FROM grid g LEFT JOIN acquired a ON a.cohort=g.cohort AND a.m=target
WHERE target < :cutoff
GROUP BY g.cohort,age,users ORDER BY 1,2;
