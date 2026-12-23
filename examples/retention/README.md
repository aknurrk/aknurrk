# Repeat purchases

In this example, 200 customers placed their first order in January. Of those customers, 110 ordered again in February and 87 in March. Someone who skipped February could still count in March.

![Customers from the January group who ordered each month](figure.svg)

The [SQL query](cohorts.sql) groups customers by the month of their first paid order. It counts each customer once per month and includes all their paid orders in revenue.

Run `python run.py` to generate sample orders, run the query in SQLite and save the results to `cohorts.csv`. You only need Python 3.
