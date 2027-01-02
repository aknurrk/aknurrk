# Applied analytics

Three decisions about credit risk, repeat purchases and product changes. Each project includes public data sources, code, plots and the numbers behind the conclusions.

| Project | Main finding | Methods |
|---|---|---|
| [Credit card default](credit/) | Reviewing 10% of accounts would flag 31% of defaults in the test set. | Gradient boosting, calibration, permutation importance, stress testing |
| [Retail retention](retention/) | First-month behavior improved repeat-purchase predictions, but individual scores were still weak. | SQL cohorts, survival analysis, time-based validation |
| [Cookie Cats experiment](product/) | Day seven retention was 0.82 points lower at level 40. The planned traffic split needs verification. | A/B testing, multiple comparisons, bootstrap, Bayesian sensitivity |

## Explore monthly sales without installing packages

[Download the HTML dashboard](https://raw.githubusercontent.com/aknurrk/aknurrk/main/examples/retention/dashboard.html) and open the saved file locally. The [retail analysis](retention/#monthly-sales-dashboard) explains how each customer is counted. From the repository root, `python examples/retention/dashboard.py` rebuilds it from the included CSV using Python’s standard library.

## Run locally

Use Python 3.12. Run the commands below in a fresh virtual environment.

```sh
git clone https://github.com/aknurrk/aknurrk.git
cd aknurrk/examples
python -m pip install -r requirements.txt
python -m unittest -v test_analysis retention.test_sales
python -m credit.risk
python -m retention.run
python -m retention.dashboard
python -m product.experiment
```

Each full analysis downloads its own data on the first run. [common.py](common.py) checks the SHA-256 digest of the archive before reading it. For offline use, put the original ZIP archive in the relevant project folder under the name `data.zip`. If a provider updates the archive, check the source version before changing the recorded digest.

Each analysis writes `results.txt`, `figure.svg` and `diagnostics.svg` inside its folder. Retail also writes `monthly.csv` and `repeat.svg`. Seeds are fixed. The tests use small in-memory cases and the included CSV and work without internet access.

## Data sources

- I. Yeh, [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI, 2009.
- D. Chen, [Online Retail](https://doi.org/10.24432/C5BW33), UCI, 2015.
- Yufeng Sui, [Mobile Games A/B Testing with Cookie Cats](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing), Kaggle.

The two UCI datasets use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These analyses use public records only. They were developed with AI assistance. No employer data or individual customer records are included in this repository.
