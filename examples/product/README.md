# Cookie Cats A/B test · Moving the first gate from level 30 to 40

[Python analysis](experiment.py) · [Statistical output](results.txt) · [Kaggle dataset](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing) · [Run locally](../README.md#run-locally)

I would keep the first gate at level 30 while checking the experiment logs. Players assigned to level 40 returned less often on day seven. The difference amounts to about 82 fewer returning players per 10,000 installs. The group sizes also raise a question about how players entered the experiment.

![Retention at level 40 fell by 0.59 percentage points on day one and 0.82 points on day seven. Only the day seven interval excludes zero.](figure.svg)

[See both groups’ retention rates, rounds played and outlier checks](diagnostics.svg)

## Why use two retention measures?

Day one measures the initial return. Day seven helps check whether the effect lasts beyond the first session. I used confidence intervals to show the size of each difference and Holm’s adjustment to account for testing two outcomes. The Python analysis also resamples each group so the conclusion can be checked against a second interval estimate.

## What changed?

I compared all 90,189 players by assigned version, including players who never reached a gate. Filtering on rounds played could bias the comparison because the gate itself might affect play.

| Return metric | Level 30 | Level 40 | Difference in percentage points | 95% interval | Holm p |
|---|---:|---:|---:|---:|---:|
| Day 1 | 44.82% | 44.23% | −0.59 | −1.24 to +0.06 | 0.0744 |
| Day 7 | 19.02% | 18.20% | −0.82 | −1.33 to −0.31 | 0.0031 |

Day seven retention fell by 4.31% relative to the level 30 group. On day one the interval still includes zero. These are separate daily outcomes. A player can return on day seven without returning on day one.

## Check the split before making a causal claim

The file contains 44,700 players in the level 30 group and 45,489 in the level 40 group. If the plan was a 50/50 split, an exact two-sided binomial test gives p = 0.0087. The file does not include the intended ratio or assignment logs.

I would check the planned allocation, duplicate installs, event delivery and whether every install had seven days of follow-up. As one sensitivity check, suppose all 789 extra observations needed to balance the arms were missing level 30 users and none returned. The difference would still be −0.49 points. Other kinds of missing data could change the result.

## Do players play fewer rounds?

One player recorded 49,854 rounds. The raw difference was −1.16 rounds per player. Capping both groups at the pooled 99.9th percentile reduced that gap to −0.10. Both approximate intervals include zero. I would avoid using average rounds as the deciding metric. The file has no purchase data, so the revenue impact remains unknown.

## Statistical checks

- I used two-sided score tests with Holm adjustment across both retention outcomes. The intervals are individual Newcombe intervals based on Wilson limits.
- A separate bootstrap with 50,000 within-group resamples gave a day seven interval of −1.32 to −0.31 points. The script samples binomial counts, which gives the same distribution as resampling binary outcomes.
- With independent Jeffreys priors, 89.2% of posterior draws showed a day seven loss greater than 0.5 points. That threshold illustrates a business decision. It was not a preregistered cutoff.
- At the observed control rate, the allocation could detect about 0.73 points with 80% power at a two-sided 5% level for a single metric. This is a planning approximation for a follow-up experiment.

All uncertainty estimates assume independent users and valid assignment. None can resolve a logging error.

## Source

[Mobile Games A/B Testing with Cookie Cats](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing), published on Kaggle by Yufeng Sui. The analysis downloads the archive and publishes aggregate results only.

## Reproduce the analysis

From a fresh clone of [aknurrk/aknurrk](https://github.com/aknurrk/aknurrk), use Python 3.12 in a virtual environment.

```sh
cd examples
python -m pip install -r requirements.txt
python -m unittest -v test_analysis
python -m product.experiment
```

The analysis downloads the source archive, checks its digest and regenerates [results.txt](results.txt) and [figure.svg](figure.svg). [Offline data setup](../README.md#run-locally).
