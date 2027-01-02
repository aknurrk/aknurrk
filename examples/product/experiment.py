"""Cookie Cats. All contrasts are gate 40 minus gate 30, by assigned user."""
import numpy as np
import pandas as pd
from scipy.stats import binomtest, norm
from common import plot_area, save_plot, load, finish, plt, TEAL, BLUE, ORANGE

Z = norm.ppf(.975)


def wilson(hits, n):
    rate = hits / n
    center = (rate + Z**2/(2*n)) / (1 + Z**2/n)
    radius = Z*np.sqrt(rate*(1-rate)/n + Z**2/(4*n*n))/(1+Z**2/n)
    return center-radius, center+radius


def retention(control, variant, rng):
    a, b = int(control.sum()), int(variant.sum())
    m, n = len(control), len(variant)
    x, y = a/m, b/n
    low0, high0 = wilson(a,m)
    low1, high1 = wilson(b,n)
    # Newcombe hybrid score interval for independent proportions.
    delta = y-x
    low = delta - np.hypot(y-low1,high0-x)
    high = delta + np.hypot(high1-y,x-low0)
    pooled = (a+b)/(m+n)
    se = np.sqrt(pooled*(1-pooled)*(1/m+1/n))
    # Resampling binary observations within an arm has a binomial count distribution.
    boot = rng.binomial(n,y,50000)/n - rng.binomial(m,x,50000)/m
    post = rng.beta(b+.5,n-b+.5,100000)-rng.beta(a+.5,m-a+.5,100000)
    return dict(control_hits=a,variant_hits=b,control=x,variant=y,delta=delta,relative=delta/x,
        low=low,high=high,p=2*norm.sf(abs(delta)/se),boot_low=np.quantile(boot,.025),
        boot_high=np.quantile(boot,.975),prob_harm=(post<0).mean(),
        prob_loss_above_half_pp=(post<-.005).mean(),
        detectable_80pct=(Z+norm.ppf(.8))*np.sqrt(x*(1-x)*(1/m+1/n)))


def holm(p):
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
    return adjusted


def rounds_summary(control, variant):
    # The cap is pooled so both groups face the same cutoff.
    pooled = np.r_[control,variant]
    out = []
    for name, cap in [("Original",np.max(pooled)), ("99.9th",np.quantile(pooled,.999)),
                      ("99th",np.quantile(pooled,.99))]:
        x, y = np.minimum(control,cap), np.minimum(variant,cap)
        diff = y.mean()-x.mean()
        se = np.sqrt(x.var(ddof=1)/len(x)+y.var(ddof=1)/len(y))
        out.append([name,cap,x.mean(),y.mean(),diff,diff-Z*se,diff+Z*se])
    return pd.DataFrame(out,columns=["cap","rounds","control","variant","delta","low","high"]).set_index("cap")


def run():
    df = load("product")
    assert len(df) == df.userid.nunique() == 90189 and not df.isna().any().any()
    assert set(df.version) == {"gate_30","gate_40"} and df.sum_gamerounds.min() >= 0
    assert all(df[c].dtype == bool for c in ("retention_1","retention_7"))
    c,t = [df[df.version==v] for v in ("gate_30","gate_40")]
    rng = np.random.default_rng(61)
    # Without a documented planned ratio, this is a conditional check.
    check = pd.Series({"gate30":len(c), "gate40":len(t), "gate40_share":len(t)/len(df),
        "p_if_half":binomtest(len(t),len(df),.5).pvalue})
    effects = pd.DataFrame({f"Day {day}":retention(c[f"retention_{day}"], t[f"retention_{day}"],rng)
                            for day in [1,7]}).T
    effects["holm_p"] = holm(effects.p.to_numpy())
    assert (effects.holm_p>=effects.p).all() and (effects.low<effects.high).all()
    rounds = rounds_summary(c.sum_gamerounds.to_numpy(),t.sum_gamerounds.to_numpy())
    # Counterfactual diagnostic only. What if all of the gap were missing control users?
    missing = len(t)-len(c)
    assert missing > 0
    d = effects.loc["Day 7"]
    sensitivity = pd.Series({f"missing_control_rate_{r}":d.variant-(d.control_hits+missing*r)/len(t)
                             for r in [0,.1,.2,.5,1]})

    fig, axes = plt.subplots(2,2,figsize=(12,7.6),layout="constrained")
    ax,bx,cx,dx = axes.ravel()
    for i,(col,label,color) in enumerate([("control","Gate 30",BLUE), ("variant","Gate 40",TEAL)]):
        bars = ax.bar(np.arange(2)+.34*(i-.5),100*effects[col],width=.33,color=color,label=label)
        ax.bar_label(bars,fmt="%.2f%%",padding=3)
    ax.set_xticks([0,1],effects.index)
    ax.set(title="Players who returned",ylabel="Retention (%)",ylim=(0,55))
    ax.legend(frameon=False)
    for panel,frame,scale,title,xlab in [
        (bx,effects,100,"Retention difference with 95% intervals","Percentage points"),
        (dx,rounds,1,"Mean rounds after capping extreme values","Rounds per player")]:
        panel.axvline(0,color=BLUE,lw=1,ls="--")
        panel.errorbar(scale*frame.delta,range(len(frame)),
            xerr=scale*np.array([frame.delta-frame.low,frame.high-frame.delta]),
            color=ORANGE,fmt="o",capsize=5,lw=2)
        panel.set_yticks(range(len(frame)),frame.index)
        panel.set_ylim(len(frame)-.4,-.6)
        panel.set(title=title,xlabel=xlab+"   (gate 40 minus gate 30)")
    for data,label,color,ls in [(c,"Gate 30",BLUE,"-"),(t,"Gate 40",TEAL,"--")]:
        values = np.sort(data.sum_gamerounds.to_numpy())
        x = np.geomspace(1,values.max(),120)
        cx.loglog(x,100*(1-values.searchsorted(x)/len(values)),label=label,color=color,ls=ls)
    cx.set(title="A few players account for the long tail",xlabel="Rounds played",ylabel="Players at or above this count (%)")
    cx.legend(frameon=False)
    save_plot("product", fig, "diagnostics.svg")

    fig, ax = plot_area("Change in player retention",
                        "Level 40 minus level 30, with individual 95% confidence intervals", 3.8)
    ax.grid(False)
    ax.grid(axis="x", color="#dce2e7", linewidth=.8)
    ax.axvline(0, color="#515d68", lw=1.2)
    for i, r in enumerate(effects.itertuples()):
        center, lo, hi = 100*r.delta, 100*r.low, 100*r.high
        ax.errorbar(center, i, xerr=[[center-lo], [hi-center]], fmt="o",
                    color="#28669a", lw=2, capsize=6, capthick=1.7, ms=9)
        ax.annotate(f"{center:+.2f}", (center,i), xytext=(0,12),
                    textcoords="offset points", ha="center", fontsize=12, color="#174a73")
    ax.set(yticks=[0,1], yticklabels=effects.index, ylim=(1.5,-.73), xlim=(-1.55,.35),
           xticks=np.arange(-1.5,.26,.25), xlabel="Difference in percentage points")
    finish("product",fig,{"Allocation check":check,"Retention in proportions":effects.T,
        "Rounds (exploratory)":rounds,"Day 7 sensitivity if 789 controls were missing":sensitivity})


if __name__ == "__main__":
    run()
