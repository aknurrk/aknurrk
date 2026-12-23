-- One row per customer and purchase day. Collapse multiple same-day invoices.
CREATE TABLE daily AS
SELECT customer, day, COUNT(DISTINCT invoice) AS orders,
       COUNT(DISTINCT sku) AS variety, SUM(units) AS units,
       SUM(cents) AS amount, MAX(uk) AS uk
FROM lines GROUP BY customer, day;
CREATE UNIQUE INDEX daily_key ON daily(customer, day);

-- LEAD supplies an outcome only. No later-day totals enter first-day features.
CREATE VIEW first_day AS
WITH sequence AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY customer ORDER BY day) AS rn,
           LEAD(day) OVER (PARTITION BY customer ORDER BY day) AS next_day
    FROM daily
)
SELECT customer, day AS start, orders, variety, units, amount/100.0 AS spend, uk,
       CAST(julianday(next_day)-julianday(day) AS INT) AS gap,
       CAST(julianday('2011-11-30')-julianday(day) AS INT) AS followup
FROM sequence WHERE rn=1;

-- Build the complete observable triangle. A missing cell inside it is zero.
CREATE VIEW cohorts AS
WITH RECURSIVE ages(age) AS (
    SELECT 0 UNION ALL SELECT age+1 FROM ages WHERE age<11
), monthly AS (
    SELECT customer, date(day,'start of month') AS month, SUM(amount) AS cents
    FROM daily GROUP BY customer, date(day,'start of month')
), tagged AS (
    SELECT *, MIN(month) OVER (PARTITION BY customer) AS cohort FROM monthly
), sizes AS (
    SELECT cohort, COUNT(*) AS n FROM tagged WHERE cohort=month GROUP BY cohort
), grid AS (
    SELECT cohort,n,age,date(cohort,'+'||age||' months') AS target
    FROM sizes CROSS JOIN ages
)
SELECT g.cohort, g.age, g.n, COUNT(t.customer) AS active,
       100.0*COUNT(t.customer)/g.n AS rate, COALESCE(SUM(t.cents),0)/100.0 AS gross_gbp
FROM grid g LEFT JOIN tagged t ON t.cohort=g.cohort AND t.month=g.target
WHERE g.target<'2011-12-01'
GROUP BY g.cohort,g.age,g.n ORDER BY g.cohort,g.age;

-- Separate day-30 forecast: compare first-day and first-month data on ONE target.
CREATE VIEW landmark AS
WITH history AS (
    SELECT f.customer, CAST(julianday(d.day)-julianday(f.start) AS INT) AS age,
           d.amount, d.orders, d.variety
    FROM first_day f JOIN daily d USING(customer)
    WHERE d.day<=date(f.start,'+60 days') AND f.followup>=60
)
SELECT customer,
       30-MAX(CASE WHEN age<=30 THEN age END) AS recency,
       SUM(CASE WHEN age<=30 THEN 1 ELSE 0 END) AS frequency,
       SUM(CASE WHEN age<=30 THEN amount ELSE 0 END)/100.0 AS monetary,
       MAX(CASE WHEN age BETWEEN 31 AND 60 THEN 1 ELSE 0 END) AS return_next
FROM history GROUP BY customer;
