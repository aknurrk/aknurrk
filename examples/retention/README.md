# Repeat purchases at a UK online retailer

[SQL](cohorts.sql) · [Python](run.py) · [Cohort data](monthly.csv) · [Model results](results.txt) · [Run locally](../README.md#run-locally)

**About 31.5% of customers returned within 60 days of their first observed purchase.** That tells us when to test a reminder. It tells us much less about who should receive one.

I looked at 541,909 transaction lines from a UK retailer and compared two ways to plan a retention campaign. The first uses purchase history to pick customers. The second uses the time since the first order to decide when to contact them.

![Monthly retention by cohort, cumulative repeat purchases and predicted versus observed rates](figure.svg)

## Reading the heatmap

Each row starts with the month a customer first appeared in the data. The number in parentheses is the size of that group. In December 2010, 885 customers made a purchase. Of those, 324 bought again in January and 286 in February. A customer can skip January and still count in February.

The denominator stays fixed. A blank cell means the retailer’s records end before we can observe the month. The heatmap leaves out month zero, when everyone bought, and the November 2011 group, which has no complete follow-up month.

## Timing a second purchase

For 3,412 customers first observed from January onward, I measured days until their next purchase on a different date. I used a Kaplan–Meier estimate because customers who first appeared in November had much less follow-up time than those who appeared in January.

| Days since first purchase | Estimated share who returned | Pointwise 95% interval |
|---|---:|---:|
| 30 | 15.9% | 14.6–17.1% |
| 60 | 31.5% | 29.9–33.1% |
| 90 | 42.5% | 40.7–44.3% |

Among the 2,731 customers with at least 60 days of follow-up, 30.6% returned within 60 days. The small difference is reassuring, although holiday demand could still affect both estimates. The intervals use Greenwood’s variance and a normal approximation.

## Can the first order predict a repeat purchase?

I trained on 1,549 customers first seen from January through April 2011. The 60-day gap before July allowed all training outcomes to become observable. I then tested on 656 different customers first seen from July through September.

The model only knew first-day spend, order count, units, unique products and whether the customer was in the UK. It could not see any future purchases.

| Predicting a return on days 1–60 | ROC-AUC | Average precision | Brier score ↓ |
|---|---:|---:|---:|
| Training repeat rate | 0.500 | 0.343 | 0.2267 |
| Logistic regression | 0.552 | 0.373 | 0.2253 |
| Gradient boosting | 0.541 | 0.358 | 0.2259 |

The logistic model’s top fifth returned at a rate of 37.4%. The middle fifth returned at 41.2%. That weak ordering makes it hard to justify a discount campaign based on the score.

## What changes after a month?

I ran a second comparison with the **same target for both models**. Would the customer buy on days 31–60? The first model used only day zero. The second added recency, number of purchase days and total spend through day 30.

| Information available | ROC-AUC | Average precision |
|---|---:|---:|
| First day | 0.528 | 0.267 |
| First month | 0.576 | 0.365 |

The AUC gain was 0.048, with a paired 95% bootstrap interval of 0.008 to 0.092 across 1,000 resamples. The extra history helped, but neither model tells us who will buy *because* of a reminder.

**Next test.** Randomly assign eligible customers who have not returned by day 30 to a reminder or no message. Measure incremental gross margin per customer over the next 30 days. That requires cost and refund data beyond this file.

## Data checks

- I removed exact duplicate rows and excluded missing customer IDs, cancellations, nonpositive quantities and prices, and the partial final month of December 2011. The source has 135,080 rows without a customer ID, so this analysis describes identifiable customers.
- The cleaned data contains 375,666 lines, 17,754 invoices and 4,297 customers. Same-day orders count as one purchase day. Gross sales sum to £8.37 million before refunds. The SQL reconciles that total to the monthly table.
- The first observed purchase may be from an existing customer. I kept December 2010 in the heatmap but excluded that opening month from time-to-repeat and prediction.
- The SQL separates first-day features from future outcomes with window functions. The [tests](../test_analysis.py) check same-day orders, inactive months, censoring and the day 30 cutoff.

## Source

D. Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The downloadable CSV contains monthly aggregates derived from the original invoices.
