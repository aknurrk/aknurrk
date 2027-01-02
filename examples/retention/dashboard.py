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
    labels = [date.fromisoformat(r["month"]) for r in rows]
    options, bars, panels = [], [], []
    # Display sales on a common axis, even as the comparison month changes.
    step = max(1, (max(r["sales"] for r in rows) + 39999999) // 40000000) * 10000000
    def tick(pence):
        if not pence:
            return "£0"
        if pence >= 100000000:
            return f"£{pence/100000000:g}m"
        return f"£{pence//100000:,}k"

    guides = "".join(
        f'<div class="guide" style="bottom:{25*k}%"><span>{tick(k*step)}</span></div>'
        for k in range(5))
    for i, row in enumerate(rows):
        caption = labels[i].strftime("%b %Y")
        tip = (f'{caption} · Returning {money(row["repeat_sales"])} · '
               f'First seen {money(row["first_sales"])}')
        bars.append(f"""<button title="{tip}" aria-label="{tip}" data-id="{i}" {'' if i else 'disabled'}>
          <span class="new" style="height:{25*row['first_sales']/step:.5f}%"></span>
          <span class="repeat" style="height:{25*row['repeat_sales']/step:.5f}%"></span>
          <span class="month">{caption[:3]}</span></button>""")
        if not i:
            continue
        last = i == len(rows)-1
        options.append(f'<option value="{i}" {"selected" if last else ""}>{caption}</option>')
        prior = rows[i-1]
        body = []
        for label, key, delta, buyers in [
                ("Returning", "repeat_sales", "repeat_change", row["buyers"] - row["first_buyers"]),
                ("First seen", "first_sales", "first_change", row["first_buyers"]),
                ("All buyers", "sales", "change", row["buyers"])]:
            body.append(f"""<tr><th scope="row">{label}</th><td>{buyers:,}</td>
              <td class="prior">{money(prior[key])}</td><td>{money(row[key])}</td>
              <td>{money(row[delta], True)}</td></tr>""")
        panels.append(f"""<section id="m{i}" {'' if last else 'hidden'}>
          <table><thead><tr><th>Customer group</th><th>Buyers</th>
          <th class="prior">{labels[i-1]:%b} sales</th><th>{labels[i]:%b} sales</th>
          <th>Change</th></tr></thead><tbody>{''.join(body)}</tbody></table></section>""")
    return (TEMPLATE.replace("OPTIONS", "".join(options)).replace("GUIDES", guides)
            .replace("BARS", "".join(bars)).replace("PANELS", "".join(panels))
            .replace("PERIOD", f"{labels[0]:%b %Y} - {labels[-1]:%b %Y}"))


TEMPLATE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Online retail | Monthly sales</title>
<style>
*{box-sizing:border-box}
body{font:16px/1.4 Arial,sans-serif;color:#242f38;background:white;margin:0;font-variant-numeric:tabular-nums}
main{max-width:870px;margin:auto;padding:24px 30px 16px}
header,.legend,.plot{display:flex;align-items:center;justify-content:space-between}
h1{font-size:25px;font-weight:500;margin:0;letter-spacing:-.45px}
p{color:#58606a;margin:2px 0}
label{color:#525964;font-size:14px;display:flex;gap:10px;align-items:center}
select{font:16px Arial,sans-serif;background:white;color:#263747;padding:7px 10px;border:1px solid #aab3bc}
.legend{justify-content:flex-start;gap:21px;margin:22px 0 18px;font-size:15px}
i{display:inline-block;width:13px;height:13px;vertical-align:-1px;margin-right:7px}
.repeat{background:#376b99}.new{background:#eaaa57}
.plot{position:relative;margin:0 0 48px 68px;height:228px}
.guide{position:absolute;width:100%;border-bottom:1px solid #dfe4e8}
.guide span,.month{position:absolute;white-space:nowrap;font-size:14px;color:#485461}
.guide span{right:calc(100% + 10px);transform:translateY(-50%)}
button{position:relative;flex:1;height:100%;background:none;border:none;display:flex;flex-direction:column;
 justify-content:flex-end;align-items:center;padding:0;cursor:pointer;opacity:1}
button[disabled]{cursor:default}
button span{width:68%}.month{width:auto;bottom:-25px}
button[aria-pressed=true] .month{color:#114670;font-weight:700;border-bottom:2px solid #376b99}
button:enabled:hover{background:#376b9910}
table{border-collapse:collapse;width:100%}
td,th{text-align:right;border-bottom:1px solid #dce1e5;padding:8px 10px;font-weight:400}
th:first-child{text-align:left}
thead{color:#455468;background:#f1f4f6}
tbody tr:last-child>*{border-top:1.5px solid #909ca5;font-weight:600}
aside,footer{font-size:14px;color:#55616b;margin:13px 0 0}
a{color:#335c7a}
@media(max-width:650px){
 main{padding:16px 10px}h1{font-size:20px}label{flex-direction:column;gap:3px;align-items:flex-start}
 select{font-size:14px;padding:5px}body{font-size:13px}
 .plot{margin-left:50px;height:180px;margin-bottom:38px}
 .guide span,.month{font-size:11px}.guide span{right:calc(100% + 4px)}
 .month{bottom:-20px}.prior{display:none}
 td,th{padding:7px 2px}aside,footer,.legend{font-size:13px}
}
@media(max-width:370px){body{font-size:11.5px}.month{font-size:10px}h1{font-size:18px}}
</style>
<main>
<header><div><h1>Monthly retail sales</h1><p>PERIOD · Gross sales in GBP</p></div>
<label>Report month<select>OPTIONS</select></label></header>
<div class="legend"><span><i class="repeat"></i>Returning</span><span><i class="new"></i>First seen</span></div>
<div class="plot">GUIDES BARS</div>
<div aria-live="polite">PANELS</div>
<aside>Change is relative to the previous month. First seen includes all purchases in a buyer’s first recorded month.</aside>
<footer>D. Chen, <a href="https://doi.org/10.24432/C5BW33">UCI Online Retail</a>
(<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>). Excludes refunds and unidentified buyers. Values rounded to the nearest pound.</footer>
</main>
<script>
const selector = document.querySelector('select');
const columns = document.querySelectorAll('button');
function update() {
  for (const panel of document.querySelectorAll('section')) panel.hidden = panel.id !== 'm' + selector.value;
  for (const column of columns) column.setAttribute('aria-pressed',column.dataset.id === selector.value);
}
for (const column of columns) column.onclick = () => { selector.value = column.dataset.id; update(); };
selector.addEventListener('change', update);
update();
</script></html>"""


if __name__ == "__main__":
    with (HERE / "monthly.csv").open(newline="", encoding="utf-8") as data:
        report = summarize(csv.DictReader(data))
    (HERE / "dashboard.html").write_text(render(report), encoding="utf-8")
    print(dict(report[-1]))
