# Applied analytics examples

These AI-assisted exercises use synthetic data only. Run each command from its subdirectory with Python 3.

## When do customers return?

**Synthetic data demonstration** · No employer or customer records.

Among 200 January customers, 110 returned in February and 87 in March. The SQL counts each paying customer once per month, retains zero-activity months and excludes unobserved months. Revenue includes all paid orders. Open cohorts.csv in Tableau and plot cohort by age, coloring cells by retention_pct.

Run `python run.py` from this directory. Uses only the Python standard library.


[Source](retention)


## Credit risk under changing default rates

**Synthetic data demonstration** · No employer or customer records.

Logistic regression ranked loans about as well as gradient boosting (AUC 0.722 versus 0.721), but average predicted default risk was only 7.0% versus 8.9% observed. Check calibration before using the estimates for reserves. The simulation deliberately increases risk over time. Train through 2022, leave 2023 for outcome maturity and evaluate on 2024. Expected loss assumes $10,000 exposure per loan, 45% severity and a common multiplier on default odds.

Run `python risk.py` from this directory. Install dependencies with `python -m pip install -r requirements.txt`.

[Source](credit)

```
LogisticRegression AUC 0.722 Brier 0.0760 Mean PD 7.00% Observed 8.90%
Odds multiplier 1 Expected loss $1260780
Odds multiplier 1.5 Expected loss $1778965
Odds multiplier 2 Expected loss $2246303
HistGradientBoostingClassifier AUC 0.721 Brier 0.0762 Mean PD 7.03% Observed 8.90%
Odds multiplier 1 Expected loss $1265253
Odds multiplier 1.5 Expected loss $1778496
Odds multiplier 2 Expected loss $2240456
```

## Should the team launch?

**Synthetic data demonstration** · No employer or customer records.

Hold. Conversion improved by 1 percentage point, but the upper confidence limit for the increase in support contacts reached 0.77 points, above the 0.50-point guardrail. The example assumes 20,000 independent users per arm, binary outcomes and a fixed horizon. Intervals are unadjusted normal approximations. Investigate support friction before repeating the test.

Run `python experiment.py` from this directory. Uses only the Python standard library.

[Source](product)

```
Conversion: +1.00% (95% CI +0.40% to +1.60%), p=0.0011
Support contacts: +0.45% (95% CI +0.13% to +0.77%), p=0.0057
Hold
```
