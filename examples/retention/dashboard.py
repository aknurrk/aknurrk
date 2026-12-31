"""Build a standalone HTML report with Python 3.12 and SQLite."""
import csv
import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def summarize(rows):
    cells = []
    for r in rows:
        month = date.fromisoformat(r["cohort"])
        age, size, buyers = (int(r[k]) for k in ("age", "n", "active"))
        pence = Decimal(r["gross_gbp"]) * 100
        if month.day != 1 or age < 0 or not 0 <= buyers <= size or (age == 0 and buyers != size):
            raise ValueError("Invalid cohort, age or customer count")
        if pence < 0 or pence != int(pence):
            raise ValueError("Expected nonnegative gross sales in whole pence")
        cells.append((month.isoformat(), age, buyers, int(pence)))
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE monthly(cohort TEXT, age INT, active INT, pence INT,
                      PRIMARY KEY (cohort, age))""")
        db.executemany("INSERT INTO monthly VALUES (?,?,?,?)", cells)
        report = db.execute((HERE / "sales.sql").read_text()).fetchall()
    if len(report) < 2:
        raise ValueError("Need two or more months")
    start = date.fromisoformat(report[0]["month"])
    expected = set()
    for i, row in enumerate(report):
        month = date.fromisoformat(row["month"])
        if 12 * (month.year - start.year) + month.month - start.month != i:
            raise ValueError("Missing calendar month")
        expected.update((row["month"], j) for j in range(len(report) - i))
        if i and row["first_change"] + row["repeat_change"] != row["change"]:
            raise ArithmeticError("Sales changes do not reconcile")
    if expected != {(c, a) for c, a, _, _ in cells}:
        raise ValueError("Incomplete cohort triangle")
    return report


def money(pence, signed=False):
    sign = "−" if pence < 0 else "+" if signed and pence else ""
    return f"{sign}£{abs(pence)/100:,.0f}"


def render(rows):
    labels = [date.fromisoformat(r["month"]).strftime("%b %Y") for r in rows]
    options, panels = [], []
    peak = max(r["sales"] for r in rows) or 1
    for i in range(1, len(rows)):
        current, prior = rows[i], rows[i - 1]
        selected = i == len(rows) - 1
        options.append(f'<option value="{i}" {"selected" if selected else ""}>{labels[i]}</option>')
        bars = []
        for j, r in enumerate(rows):
            bars.append(f"""<div class="row {'focus' if j == i else ''}">
            <span>{labels[j]}</span><div class="strip">
            <i style="width:{100*r['repeat_sales']/peak:.3f}%"></i>
            <i style="width:{100*r['first_sales']/peak:.3f}%"></i></div>
            <span>{money(r['sales'])}</span></div>""")
        change = current["change"]
        rate = f'{change/prior["sales"]:+.1%}' if prior["sales"] else "No base"
        body = []
        for label, key, delta, buyers in [
                ("Returning", "repeat_sales", "repeat_change", current["buyers"] - current["first_buyers"]),
                ("First seen", "first_sales", "first_change", current["first_buyers"]),
                ("All buyers", "sales", "change", current["buyers"])]:
            body.append(f"""<tr><th>{label}</th><td>{buyers:,}</td>
            <td>{money(current[key])}</td><td>{money(current[delta], True)}</td></tr>""")
        panels.append(f"""<section id="m{i}" {'' if selected else 'hidden'}>
        <h1>{money(current['sales'])} <small>{rate}</small></h1>
        <p>Gross sales in {labels[i]} · {money(change, True)} vs {labels[i-1]}</p>
        <h2>Where did the change come from?</h2>
        <table><thead><tr><th>Group</th><th>Buyers</th><th>Sales</th><th>Change</th></tr></thead>
        <tbody>{''.join(body)}</tbody></table>
        <h2>Gross sales by month</h2>
        <div class="legend"><b>●</b> Returning &nbsp; <b>●</b> First seen</div>
        {''.join(bars)}</section>""")
    return TEMPLATE.replace("OPTIONS", "".join(options)).replace("PANELS", "".join(panels))


TEMPLATE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>UK online retail | Monthly sales</title>
<style>
body{font:16px/1.4 system-ui,sans-serif;color:#163448;background:#f1f5f6;margin:0;font-variant-numeric:tabular-nums}
main{max-width:710px;margin:auto;background:white;padding:clamp(14px,4vw,40px)}
header,.row{display:flex;align-items:center;justify-content:space-between;gap:10px}
header{font-weight:650;border-bottom:1px solid #b8c9d1;padding-bottom:14px}
select{font:inherit;background:white;color:#174460;padding:6px;border-radius:5px;border:1px solid #9eafb7}
h1{font-size:clamp(30px,6vw,46px);letter-spacing:-1.5px;margin:18px 0 0}
small{font-size:.47em;letter-spacing:0;color:#326577}
h2{font-size:1.12em;margin:24px 0 8px}p,footer,.legend{color:#4b6270;margin:0}
table{border-collapse:collapse;width:100%;font-size:.93em}td,th{text-align:right;border-bottom:1px solid #d9e3e6;padding:7px 0}
th:first-child{text-align:left}tbody tr:last-child{background:#f1f6f8;font-weight:650}
.strip{display:flex;flex:1;height:13px}i{background:#176582}i+i{background:#eda750}
.row,.legend,footer{font-size:.86em}b{color:#176582}b+b{color:#b97813}
.row{padding:3px 0}.row span{width:76px}.row span:last-child{text-align:right;width:90px}
.focus{font-weight:bold;background:#eaf3f7}.legend{margin-bottom:10px}
footer{border-top:1px solid #b8c9d1;margin-top:18px;padding-top:12px}a{color:#125878}
@media(max-width:510px){body{font-size:14px}.row{gap:5px}.row span{width:62px}.row span:last-child{width:76px}}
</style><main><header>UK online retail<select aria-label="Reporting month">OPTIONS</select></header>
<div aria-live="polite">PANELS</div>
<footer>First seen includes all sales in a buyer’s first recorded month. Returning buyers first appeared in an earlier month.
December 2010 starts the file. Earlier purchases are unknown. Figures exclude refunds and unidentified customers.
Values round independently to the nearest pound.<br>
Aknur Kalilayeva · Adapted from D. Chen, <a href="https://doi.org/10.24432/C5BW33">UCI Online Retail</a>
(<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</footer></main>
<script>
const selector = document.querySelector('select');
function update() {
  for (const panel of document.querySelectorAll('section')) panel.hidden = panel.id !== 'm' + selector.value;
}
selector.addEventListener('change', update);
update();
</script></html>"""


if __name__ == "__main__":
    with (HERE / "monthly.csv").open(newline="", encoding="utf-8") as data:
        report = summarize(csv.DictReader(data))
    (HERE / "dashboard.html").write_text(render(report), encoding="utf-8")
    print(dict(report[-1]))
