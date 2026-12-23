# How many customers come back?

In this simulated store, 200 customers made their first purchase in January. Of those, 110 bought something in February and 87 bought something in March. A customer can skip February and still count in March.

Run `python run.py` here using Python 3. It generates sample orders, runs [the SQL query](cohorts.sql) in SQLite and writes `cohorts.csv`.

Each row follows one group of customers for one month. The query counts a customer once even if they placed several paid orders. Revenue includes every paid order. Months beyond the observation window are left out.
