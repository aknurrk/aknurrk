# Loan defaults

I trained two models on simulated loans from 2019 through 2022. I left a year for borrowers to make payments and tested the models on 4,000 loans from 2024.

Both models expected about 7% of borrowers to default. In the test data, 8.9% did. I built a gradual increase in default risk into the simulation.

![Predicted and observed default rates](figure.svg)

The [script](risk.py) also estimates losses if the odds of default rise by 50% or double. Each loan has a $10,000 balance and loses 45% of that balance if the borrower defaults.

Run `python -m pip install -r requirements.txt`, then `python risk.py`.
