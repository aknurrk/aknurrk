# A/B test results

In this simulated test, conversion rose from 10% to 11%. More people also contacted support.

![Changes in conversion and support contacts with 95% confidence intervals](figure.svg)

I set a limit of 0.5 percentage points for the increase in support contacts. The estimate was 0.45 points, but the 95% confidence interval went up to 0.77. I’d look into why people needed help before rolling out the change.

Run `python experiment.py` with Python 3. The [script](experiment.py) compares two groups of 20,000 users and calculates a separate confidence interval for each outcome.
