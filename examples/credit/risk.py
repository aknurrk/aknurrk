import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.ensemble import HistGradientBoostingClassifier

rng = np.random.default_rng(42)
# Each row represents one loan with a fully observed 12-month outcome.
year = np.repeat(np.arange(2019,2025),4000)
dti, util = rng.beta(2,4,(2,len(year)))
x = np.column_stack([dti,util])
logit = -5 + 4*dti + 2*util + 1.2*(util>.7) + .07*(year-2019)
y = rng.random(len(year)) < 1/(1+np.exp(-logit))
train, test = year<=2022, year==2024
assert year[train].max()+1<year[test].min()
for model in [LogisticRegression(),HistGradientBoostingClassifier(random_state=42)]:
    model.fit(x[train],y[train])
    p = model.predict_proba(x[test])[:,1]
    print(type(model).__name__, 'AUC %.3f Brier %.4f Mean PD %.2f%% Observed %.2f%%' %
          (roc_auc_score(y[test],p),brier_score_loss(y[test],p),100*p.mean(),100*y[test].mean()))
    for multiplier in (1,1.5,2):
        stressed = multiplier*p/(1-p+multiplier*p)
        print('Odds multiplier',multiplier,'Expected loss $%.0f' % (stressed.sum()*10000*.45))
