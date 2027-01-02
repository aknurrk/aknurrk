"""Predict next-month default. All splits are by account, within one vintage."""
import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.calibration import calibration_curve
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, log_loss
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from common import plot_area, save_plot, load, finish, plt, TEAL, BLUE, ORANGE

SEED = 2027


def features(df):
    # September first. Zero and negative status codes are not months overdue.
    status = df[["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]]
    bills = df.filter(regex=r"^BILL_AMT")
    paid = df.filter(regex=r"^PAY_AMT")
    limit = df.LIMIT_BAL
    assert (limit > 0).all() and bills.shape[1] == paid.shape[1] == 6
    blocks = {
        "Payment history": status.assign(
            late_months=(status > 0).sum(axis=1),
            worst_delay=status.clip(lower=0).max(axis=1),
            recent_delay=status.iloc[:, :3].clip(lower=0).mean(axis=1),
            severe=(status >= 2).sum(axis=1)),
        "Bills and utilization": bills.assign(
            last_util=bills.BILL_AMT1 / limit,
            mean_util=bills.mean(axis=1) / limit,
            balance_change=(bills.BILL_AMT1 - bills.BILL_AMT6) / limit,
            over_limit=bills.gt(limit, axis=0).sum(axis=1)),
        "Payments": np.log1p(paid).assign(
            zero_months=(paid == 0).sum(axis=1),
            recent_share=paid.iloc[:, :3].sum(axis=1) / limit),
        "Credit line": np.log1p(limit).to_frame()
    }
    X = pd.concat(blocks.values(), axis=1)
    assert np.isfinite(X).all().all() and X.columns.is_unique
    return X, blocks


def scores(y, p):
    return dict(auc=roc_auc_score(y, p), ap=average_precision_score(y, p),
                brier=brier_score_loss(y, p), logloss=log_loss(y, p),
                mean_pd=p.mean(), actual=y.mean())


def odds(p):
    return logit(np.clip(p, 1e-6, 1 - 1e-6)).reshape(-1, 1)


def run():
    df = load("credit")
    assert len(df) == df.ID.nunique() == 30000 and not df.isna().any().any()
    X, blocks = features(df)
    y = df["default payment next month"].to_numpy()
    assert set(y) == {0, 1}
    def split(ids, n):
        return train_test_split(ids, test_size=n, random_state=SEED, stratify=y[ids])
    dev, test = split(np.arange(len(y)), 4500)
    dev, cal = split(dev, 3000)
    train, tune = split(dev, 4500)
    assert len(np.unique(np.r_[train, tune, cal, test])) == len(y)
    def boost(leaves, steps):
        return HistGradientBoostingClassifier(max_leaf_nodes=leaves, max_iter=steps,
            learning_rate=.06, min_samples_leaf=60, l2_regularization=3,
            early_stopping=False, random_state=SEED)

    grid = {}
    for leaves in (7, 15, 31):
        for steps in (60, 120):
            model = boost(leaves, steps).fit(X.iloc[train], y[train])
            grid[leaves, steps] = log_loss(y[tune], model.predict_proba(X.iloc[tune])[:, 1])
    best = min(grid, key=grid.get)
    gb = boost(*best).fit(X.iloc[dev], y[dev])
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X.iloc[dev], y[dev])
    # Separate calibration set. No test labels enter model selection.
    scale = LogisticRegression(C=1e5).fit(odds(gb.predict_proba(X.iloc[cal])[:, 1]), y[cal])
    def predict(x):
        return scale.predict_proba(odds(gb.predict_proba(x)[:, 1]))[:, 1]
    xt, yt = X.iloc[test], y[test]
    base, raw, p = lr.predict_proba(xt)[:, 1], gb.predict_proba(xt)[:, 1], predict(xt)
    estimates = {"Constant": np.full(len(test), y[dev].mean()), "Logistic": base,
                 "Boosted": raw, "Calibrated": p}
    metrics = pd.DataFrame({k: scores(yt, v) for k, v in estimates.items()}).T
    rng = np.random.default_rng(SEED)
    diffs = []
    for _ in range(1000):
        j = rng.integers(len(test), size=len(test))
        diffs.append(roc_auc_score(yt[j], p[j]) - roc_auc_score(yt[j], base[j]))
    interval = pd.DataFrame([np.quantile(diffs, [.025, .975])], columns=["lower", "upper"])

    # Permute whole feature families together to preserve within-family dependence.
    drops = {}
    for group, frame in blocks.items():
        perm = xt.copy()
        loss = []
        for _ in range(12):
            perm[frame.columns] = xt[frame.columns].to_numpy()[rng.permutation(len(xt))]
            loss.append(metrics.loc["Calibrated", "auc"] - roc_auc_score(yt, predict(perm)))
        drops[group] = [np.mean(loss), np.std(loss)]
    imp = pd.DataFrame(drops, index=["mean_drop", "sd"]).T.sort_values("mean_drop")
    order = np.argsort(-p, kind="stable")
    curve = np.cumsum(yt[order]) / yt.sum()
    review = []
    for share in (.05, .10, .20):
        j = order[:round(len(order) * share)]
        review.append([share, len(j), yt[j].sum(), yt[j].mean(), yt[j].sum()/yt.sum(),
                       yt[j].mean()/yt.mean()])
    capacity = pd.DataFrame(review, columns=["share", "n", "defaults", "precision", "recall", "lift"])
    # Hypothetical same exposure and severity for every test account.
    stress = []
    for factor in (1, 1.5, 2):
        stressed = factor*p/(1 - p + factor*p)
        stress.append([factor, stressed.mean(), stressed.sum(), stressed.sum()*10000*.45])
    stress = pd.DataFrame(stress, columns=["odds_multiplier", "avg_pd", "expected_defaults", "loss_NTD"])
    assert stress.loss_NTD.is_monotonic_increasing and np.isclose(curve[-1], 1)
    age = pd.cut(df.AGE.iloc[test], [0, 29, 44, 59, 120])
    audit = pd.DataFrame({"age": age, "predicted": p, "observed": yt}).groupby("age", observed=True).agg(
        accounts=("observed","size"), predicted=("predicted","mean"), observed=("observed","mean"))

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    ax, bx, cx, dx = axes.ravel()
    ax.plot([0, 85], [0, 85], "--", color="grey", lw=1)
    for k, color in [("Logistic", BLUE), ("Calibrated", TEAL)]:
        observed, predicted = calibration_curve(yt, estimates[k], n_bins=10, strategy="quantile")
        ax.plot(predicted*100, observed*100, "o-", color=color, label=k)
    ax.legend(frameon=False)
    ax.set(title="Default rates by score decile", xlabel="Predicted (%)", ylabel="Observed (%)")
    bx.plot(np.arange(1, len(p)+1)/len(p)*100, curve*100, color=TEAL, lw=2.5)
    bx.plot([0,100], [0,100], "--", color="grey")
    bx.scatter(capacity.share*100, capacity.recall*100, color=ORANGE, zorder=4)
    bx.set(title="Defaults captured at each review capacity", xlabel="Accounts reviewed (%)",
           ylabel="Share of all defaults (%)")
    cx.barh(imp.index, imp.mean_drop, color=BLUE, xerr=imp.sd, capsize=3)
    cx.set(title="What changes the ranking?", xlabel="AUC drop after shuffling each group")
    dx.bar(["Baseline", "1.5× odds", "2× odds"], stress.loss_NTD/1e6, color=[TEAL, BLUE, ORANGE])
    dx.set(title="Loss under hypothetical stress", ylabel="NT$ millions")
    save_plot("credit", fig, "diagnostics.svg")

    fig, ax = plot_area("Defaults found as the review queue grows",
                        f"{len(yt):,} test accounts ranked by risk, including {yt.sum():,} defaults", 5)
    reviewed = np.arange(1, len(p)+1)
    found = np.cumsum(yt[order])
    ax.plot(reviewed, found, color="#28669a", lw=2.25)
    ax.plot([0, len(p)], [0, yt.sum()], "--", color="#777f87", lw=1.4)
    ax.text(3180, 480, "Random selection", ha="center", color="#53606e", fontsize=11.5)
    for r in capacity.iloc[1:].itertuples():
        ax.plot(r.n, r.defaults, "o", ms=8, color="#28669a", mec="white", mew=1.5)
        ax.vlines(r.n, 0, r.defaults, color="#7095b5", ls=":", lw=1.2)
        ax.annotate(f"{int(r.defaults)}", (r.n, r.defaults),
                    xytext=(-5, 8), textcoords="offset points", va="bottom", ha="right",
                    color="#174a73", fontsize=11.5)
    ticks = [0, 450, 900, 1800, 2700, 3600, 4500]
    ax.set(xticks=ticks, xticklabels=[f"{n:,}" for n in ticks],
           yticks=np.arange(0, 1001, 200), xlim=(0, len(p)), ylim=(0, 1000),
           xlabel="Accounts reviewed, highest risk first")
    finish("credit", fig, {"Validation log loss by leaves and iterations":pd.Series(grid),
        "Holdout":metrics, "Paired 95% bootstrap CI, AUC difference vs logistic":interval,
        "Review capacity":capacity, "Permutation importance":imp, "Scenario assumptions":stress,
        "Age audit (excluded from training)":audit})


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        run()
