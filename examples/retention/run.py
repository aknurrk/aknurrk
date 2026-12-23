import csv, random, sqlite3
from pathlib import Path

rng = random.Random(17)
db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE orders(customer INT,purchased TEXT,cents INT,status TEXT)')
for i in range(1200):
    first = 1+i//200
    for m in range(first,9):
        if m==first or rng.random()<.55/(m-first)**.5:
            for _ in range(rng.randint(1,3)):
                db.execute('INSERT INTO orders VALUES(?,?,?,?)',
                           (i,f'2026-{m:02}-12',rng.randint(500,12000),'paid'))
db.execute("INSERT INTO orders VALUES(9999,'2026-01-01',100,'cancelled')")
rows = db.execute(Path('cohorts.sql').read_text(),{'cutoff':'2026-09-01'})
with open('cohorts.csv','w',newline='') as file:
    writer = csv.writer(file)
    writer.writerow([c[0] for c in rows.description])
    for row in rows:
        assert row[2]==200 and row[4]<=100 and (row[1] or row[4]==100)
        writer.writerow(row)
