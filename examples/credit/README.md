# Can a credit model rank loans well and still underestimate risk?

Yes. In this synthetic example, logistic regression predicted an average default probability of 7.0%. The actual share of simulated borrowers who defaulted was 8.9%. Gradient boosting missed by almost as much.

I’d check how closely predictions match observed defaults across risk bands before using either model to estimate losses.

## Run the example

Run `python -m pip install -r requirements.txt`, then `python risk.py`. The script trains on loans through 2022, allows a year for outcomes to become known and tests on 2024 loans. Default risk rises over time by design.

The stress test multiplies default odds by 1, 1.5 and 2. It assumes $10,000 outstanding per loan and a 45% loss if the borrower defaults.
