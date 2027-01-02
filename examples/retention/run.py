"""Customer-level retention, censored time to repeat and a future-cohort test."""
import sqlite3

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from common import plot_area, save_plot, load, finish, ROOT, plt, TEAL, BLUE

FOLDER = ROOT / "retention"


def prepare(data):
    assert len(data) == 541909
    a = data.drop_duplicates().copy()
    keep = (a.CustomerID.notna() & (a.Quantity > 0) & (a.UnitPrice > 0)
            & ~a.InvoiceNo.astype(str).str.startswith("C")
            & (a.InvoiceDate < "2011-12-01"))
    a = a.loc[keep]
    return pd.DataFrame(dict(customer=a.CustomerID.astype(int), invoice=a.InvoiceNo.astype(str),
        day=a.InvoiceDate.dt.strftime("%Y-%m-%d"), sku=a.StockCode.astype(str), units=a.Quantity,
        cents=(100*a.Quantity*a.UnitPrice).round().astype(int), uk=a.Country.eq("United Kingdom").astype(int)))


def queries(lines):
    with sqlite3.connect(":memory:") as db:
        lines.to_sql("lines", db, index=False)
        db.executescript((FOLDER / "cohorts.sql").read_text())
        monthly = pd.read_sql_query("SELECT * FROM cohorts", db)
        month = pd.read_sql_query("SELECT * FROM landmark", db)
        buyers = pd.read_sql_query("SELECT * FROM first_day ORDER BY customer", db)
    assert buyers.customer.is_unique and len(buyers) == lines.customer.nunique()
    assert (monthly.query("age == 0").rate == 100).all()
    assert len(monthly) == 78 and monthly.rate.between(0, 100).all()
    assert round(monthly.gross_gbp.sum()*100) == lines.cents.sum()
    assert (buyers.gap.dropna() > 0).all() and (buyers.gap.fillna(0) <= buyers.followup).all()
    return monthly, buyers, month


def repeat_curve(a):
    # Product-limit estimate. Observed events precede same-day censoring.
    duration = a.gap.fillna(a.followup).to_numpy()
    counts = np.bincount(duration.astype(int))
    risk = counts[::-1].cumsum()[::-1]
    events = np.bincount(a.gap.dropna().astype(int), minlength=len(counts))
    survival = np.cumprod(1-events/risk)
    greenwood = np.cumsum(events/np.maximum(1, risk*(risk-events)))
    half = 1.96*survival*np.sqrt(greenwood)
    return pd.DataFrame(dict(at_risk=risk, repeat=1-survival,
        low=np.maximum(0,1-survival-half), high=np.minimum(1,1-survival+half)))


def predict(a):
    # Forecast from end of day zero. All training labels mature before July.
    train = a.start.between("2011-01-01", "2011-04-30")
    test = a.start.between("2011-07-01", "2011-09-30")
    assert a.loc[test | train, "followup"].min() >= 60
    assert pd.Timestamp(a.loc[train,"start"].max())+pd.Timedelta(days=60) < pd.Timestamp(a.loc[test,"start"].min())
    x = np.log1p(a[["orders", "variety", "units", "spend", "uk"]])
    y = a.gap.le(60).astype(int)
    yt = y[test].to_numpy()
    models = {"Logistic": make_pipeline(StandardScaler(), LogisticRegression()),
              "Boosted": HistGradientBoostingClassifier(max_leaf_nodes=5, min_samples_leaf=45,
                  learning_rate=.05, max_iter=75, l2_regularization=4, random_state=27)}
    estimates = {"Training rate":np.full(len(yt), y[train].mean())}
    for name, model in models.items():
        model.fit(x[train], y[train])
        estimates[name] = model.predict_proba(x[test])[:,1]
    performance = {}
    for name, p in estimates.items():
        performance[name] = dict(auc=roc_auc_score(yt,p), ap=average_precision_score(yt,p),
                                 brier=brier_score_loss(yt,p), predicted=p.mean(), actual=yt.mean())
    # Fixed, interpretable model for the targeting example.
    p = estimates["Logistic"]
    q = pd.DataFrame(dict(pred=p, actual=yt, score_band=pd.qcut(p,5,labels=False,duplicates="drop")+1))
    bands = q.groupby("score_band").agg(n=("actual","size"), predicted=("pred","mean"), observed=("actual","mean"))
    rng = np.random.default_rng(82)
    j = rng.integers(len(yt), size=(1000,len(yt)))
    auc = [roc_auc_score(yt[k],p[k]) for k in j if np.unique(yt[k]).size == 2]
    print("Train/test:", train.sum(), test.sum(), "Logistic AUC interval", np.quantile(auc,[.025,.975]))
    return pd.DataFrame(performance).T, bands, pd.Series(np.quantile(auc,[.025,.975]), index=["lower","upper"])


def landmark_study(buyers, month):
    a = buyers.merge(month, on="customer", validate="one_to_one")
    assert len(a) == (buyers.followup >= 60).sum()
    assert a.recency.between(0,30).all() and ((a.frequency>1)==a.gap.le(30)).all()
    train = a.start.between("2011-01-01","2011-04-30")
    test = a.start.between("2011-07-01","2011-09-30")
    y = a.return_next
    yt = y[test].to_numpy()
    first = ["orders","variety","units","spend","uk"]
    predictions, metrics = [], {}
    for name, features in [("Day zero",first),("Day 30",first+["recency","frequency","monetary"])]:
        x = np.log1p(a[features])
        model = make_pipeline(StandardScaler(),LogisticRegression()).fit(x[train],y[train])
        p = model.predict_proba(x[test])[:,1]
        predictions.append(p)
        metrics[name] = dict(auc=roc_auc_score(yt,p), ap=average_precision_score(yt,p),
                             brier=brier_score_loss(yt,p), observed=yt.mean(), predicted=p.mean())
    rng = np.random.default_rng(30)
    diffs = []
    for _ in range(1000):
        j = rng.integers(len(yt),size=len(yt))
        diffs.append(roc_auc_score(yt[j],predictions[1][j])-roc_auc_score(yt[j],predictions[0][j]))
    return pd.DataFrame(metrics).T, pd.Series(np.quantile(diffs,[.025,.975]),index=["lower","upper"])


def run():
    raw = load("retention")
    lines = prepare(raw)
    monthly, buyers, month = queries(lines)
    lm, lm_ci = landmark_study(buyers, month)
    # Exclude the first observed month from follow-up analyses (left boundary).
    eligible = buyers[buyers.start >= "2011-01-01"]
    km = repeat_curve(eligible)
    complete = eligible[eligible.followup >= 60]
    perf, bands, ci = predict(buyers)
    audit = pd.Series({"raw_lines":len(raw), "missing_customer":raw.CustomerID.isna().sum(),
        "exact_duplicates":raw.duplicated().sum(), "kept_lines":len(lines),
        "invoices":lines.invoice.nunique(), "customers":len(buyers),
        "gross_gbp":lines.cents.sum()/100, "km_customers":len(eligible),
        "complete_60d":len(complete), "observed_60d_rate":complete.gap.le(60).mean(),
        "training_customers":buyers.start.between("2011-01-01","2011-04-30").sum(),
        "test_customers":bands.n.sum()})
    monthly.to_csv(FOLDER/"monthly.csv", index=False, float_format="%.3f")
    matrix = monthly.pivot(index="cohort", columns="age",values="rate").iloc[:-1,1:]
    fig = plt.figure(figsize=(12,10),layout="constrained")
    grid = fig.add_gridspec(2,2,height_ratios=[1.55,1])
    ax, bx, cx = fig.add_subplot(grid[0,:]), fig.add_subplot(grid[1,0]), fig.add_subplot(grid[1,1])
    ax.imshow(matrix, cmap="BuGn", aspect="auto", vmin=0, vmax=60)
    for (r,c),v in np.ndenumerate(matrix.to_numpy()):
        if np.isfinite(v):
            ax.text(c,r,f"{v:.0f}%",ha="center",va="center",color="white" if v>38 else BLUE)
    labels = pd.to_datetime(matrix.index).strftime("%b %Y")
    sizes = monthly.query("age==0").n.to_list()
    ax.set_yticks(range(len(labels)), [f"{s}   ({n})" for s,n in zip(labels,sizes)])
    ax.set_xticks(range(11),range(1,12))
    ax.set(title="Share of each cohort buying again in a given month", xlabel="Months since first observed purchase")
    curve = km.iloc[:181]
    bx.step(curve.index, 100*curve.repeat, color=TEAL, where="post")
    bx.fill_between(curve.index, 100*curve.low, 100*curve.high, color=TEAL, alpha=.18,step="post")
    bx.set(title="Time to a second purchase day",xlabel="Days since first purchase",ylabel="Cumulative repeat buyers (%)")
    cx.bar(bands.index,100*bands.observed,color=BLUE,label="Observed")
    cx.plot(bands.index,100*bands.predicted,"o--",color="#d47826",label="Predicted")
    cx.set(title="July to September holdout", ylabel="60-day repeat rate (%)",xlabel="Logistic score quintile, low to high")
    cx.set_xticks(bands.index)
    cx.legend(frameon=False)
    save_plot("retention", fig, "diagnostics.svg")

    fig, ax = plot_area("Time to a second purchase",
                        f"Kaplan-Meier estimate for {len(eligible):,} buyers with a 95% confidence band")
    ax.fill_between(curve.index, 100*curve.low, 100*curve.high, color="#b4d8e8",
                    alpha=.8, step="post")
    ax.step(curve.index, 100*curve.repeat, color="#245f89", lw=2.1, where="post")
    for day in (30, 60, 90):
        pct = 100 * curve.loc[day, "repeat"]
        ax.vlines(day, 0, pct, ls=":", color="#8195a5", lw=1.1)
        ax.plot(day, pct, "o", ms=8, color="#245f89", mec="white", mew=1.5)
        ax.annotate(f"{pct:.1f}%", (day,pct), xytext=(11,-6),
                    textcoords="offset points", va="top", color="#164a73", fontsize=12)
    ax.set(xticks=np.arange(0,181,30), xlim=(0,180), ylim=(0,70),
           yticks=range(0,71,10), yticklabels=[f"{v}%" for v in range(0,71,10)],
           xlabel="Days since the first recorded purchase")
    save_plot("retention", fig, "repeat.svg")

    fig, ax = plot_area("Repeat purchases by month of first order",
                        "Share of each group buying again, by months since the first order", 5.6)
    fig.subplots_adjust(left=.215, right=.985, bottom=.04, top=.77)
    ax.grid(False)
    ax.imshow(matrix, cmap="Blues", vmin=0, vmax=56, aspect="auto")
    ax.set_xticks(range(len(matrix.columns)), matrix.columns)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(labels)), [f"{s}   ({n})" for s,n in zip(labels,sizes)])
    ax.tick_params(axis="both", labelsize=10.7)
    for pos in np.arange(.5, len(matrix), 1):
        ax.axvline(pos, c="white", lw=1.25)
        ax.axhline(pos, c="white", lw=1.25)
    for (r, col), value in np.ndenumerate(matrix.to_numpy()):
        if np.isfinite(value):
            ax.text(col, r, f"{value:.0f}%", ha="center", va="center", fontsize=10.4,
                    color="white" if value >= 32 else "#112a43")
    finish("retention",fig,{"Data checks":audit,"Time to repeat":km.loc[[30,60,90,180]],
        "Future cohorts":perf, "Paired row bootstrap, logistic AUC 95% CI":ci,"Score quintiles":bands,
        "Days 31-60 target, logistic regression":lm, "Added month history, paired AUC gain 95% CI":lm_ci})


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        run()
