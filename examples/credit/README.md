# Credit card default risk in Taiwan

[Model code](risk.py) · [Full results](results.txt) · [Data](https://doi.org/10.24432/C55S3H) · [Run locally](../README.md#run-locally)

With capacity to review 450 of 4,500 accounts, the model flagged 312 of the 995 accounts that defaulted the next month. That is about three times as many as a random sample of the same size would catch. It also flagged 138 accounts that did not default.

I used a review queue to measure the practical value of ranking accounts. The dataset has no record of outreach or intervention, so it cannot tell us whether a review would have prevented a default.

![The highest-ranked 450 accounts include 312 defaults. At 900 accounts the total rises to 499. The dashed line shows expected results from random selection.](figure.svg)

## Why compare two models?

Logistic regression gave me a baseline I could explain. I used gradient boosting to test whether combinations of late payments, balances and utilization could improve the ranking. I evaluated both on the same accounts and counted defaults at fixed review limits because the team can only inspect a fraction of the portfolio.

## How much does a larger queue buy?

| Share reviewed | Accounts | Defaults found | Precision | Share of defaults found |
|---|---:|---:|---:|---:|
| 5% | 225 | 165 | 73.3% | 16.6% |
| 10% | 450 | 312 | 69.3% | 31.4% |
| 20% | 900 | 499 | 55.4% | 50.2% |

Expanding from 450 to 900 reviews adds 187 defaults. That second group has a 41.6% default rate. The value of expanding depends on the cost and effectiveness of each review.

## Model comparison

[View calibration, permutation importance and loss scenarios](diagnostics.svg)

I used six months of bills, repayments and delinquency history. The features include months overdue, recent delays, balance changes, utilization and months with no payment. I left ID, sex, marital status, education and age out of training.

| Held-out model | ROC-AUC ↑ | Average precision ↑ | Brier score ↓ | Log loss ↓ |
|---|---:|---:|---:|---:|
| Training default rate | 0.500 | 0.221 | 0.17222 | 0.52831 |
| Standardized logistic regression | 0.773 | 0.518 | 0.13871 | 0.44138 |
| Histogram gradient boosting | 0.790 | 0.551 | 0.13467 | 0.42656 |
| Boosting with sigmoid calibration | 0.790 | 0.551 | 0.13471 | 0.42667 |

Boosting improved AUC by 0.017 over logistic regression. The paired 95% bootstrap interval was 0.009 to 0.026 across 1,000 resamples of test accounts. Shuffling payment history as a group reduced AUC by 0.187 on average. That measures the model's dependence on the features, not a causal effect.

The extra calibration step preserved the ranking but slightly worsened both probability scores. It estimated a 22.66% average default rate against 22.11% observed. I would carry the simpler uncalibrated model into a new validation period. The charts and scenarios retain the calibrated model so the comparison is transparent.

## Validation and stress testing

- I split 30,000 accounts into 18,000 for training, 4,500 for tuning, 3,000 for calibration and 4,500 for testing. Each split preserves the default rate. All accounts come from the same 2005 period.
- I compared six combinations of tree size and iteration count by validation log loss. I refit the selected model (31 leaves, 60 iterations) on training and tuning data, then fit a sigmoid to its log odds on the calibration set.
- The age breakdown in [results](results.txt) checks for gaps between predicted and observed rates. Only 47 test accounts were older than 59. This check alone cannot establish fairness.
- For a hypothetical exposure of NT$10,000 per account and 45% loss given default, doubling default odds raises estimated loss from NT$4.59 million to NT$6.76 million. I used the same exposure for each account because a credit limit is not a measured balance at default.

This is a historical model comparison. A lending application would need current data, validation on later account vintages and an independent review of model risk and fairness.

## Source

I. Yeh (2009), [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script derives features and reports aggregate results.

## Reproduce the analysis

From a fresh clone of [aknurrk/aknurrk](https://github.com/aknurrk/aknurrk), use Python 3.12 in a virtual environment.

```sh
cd examples
python -m pip install -r requirements.txt
python -m unittest -v test_analysis
python -m credit.risk
```

The analysis downloads the source archive, checks its digest and regenerates [results.txt](results.txt) and [figure.svg](figure.svg). [Offline data setup](../README.md#run-locally).
