# Aknur Kalilayeva

I build insurance risk models and Tableau dashboards at COUNTRY Financial. I’m finishing an M.S. in Statistics at the University of Illinois Urbana-Champaign and looking for full-time roles in data science, analytics and financial risk after May 2027.

[LinkedIn](https://www.linkedin.com/in/aknurk/) · [Google Scholar](https://scholar.google.com/citations?user=Nh9kOBUAAAAJ&hl=en) · [Email](mailto:aknurkalilaeva@gmail.com)

## Selected projects

| Question | What I found | Explore |
|---|---|---|
| [Which credit accounts should a team review first?](https://github.com/aknurrk/aknurrk/tree/main/examples/credit) | The highest-risk 10% of accounts included 312 of 995 defaults. Expanding the queue by 450 accounts found 187 more. | [Python](https://github.com/aknurrk/aknurrk/blob/main/examples/credit/risk.py) · [Review curve](https://github.com/aknurrk/aknurrk/blob/main/examples/credit/figure.svg) |
| [What drove November’s retail sales increase?](https://github.com/aknurrk/aknurrk/tree/main/examples/retention) | Returning customers spent £158,857 more, offsetting a £38,294 fall in sales to first-seen buyers. | [SQL](https://github.com/aknurrk/aknurrk/blob/main/examples/retention/sales.sql) · [Dashboard](https://github.com/aknurrk/aknurrk/tree/main/examples/retention#monthly-sales-dashboard) |
| [Should a game move its first gate from level 30 to 40?](https://github.com/aknurrk/aknurrk/tree/main/examples/product) | Day-seven retention was 0.82 percentage points lower in the later-gate group. I’d verify assignment before changing the game. | [A/B test](https://github.com/aknurrk/aknurrk/blob/main/examples/product/experiment.py) · [Results](https://github.com/aknurrk/aknurrk/blob/main/examples/product/results.txt) |
| [How precisely can we estimate market drawdowns?](https://github.com/aknurrk/Monte-Carlo-Simulation) | Importance sampling halved the standard error at a fixed budget of 100,000 paths. An overly aggressive shift made results less stable. | [Python](https://github.com/aknurrk/Monte-Carlo-Simulation/blob/main/sensitivity.py) · [Slides](https://github.com/aknurrk/Monte-Carlo-Simulation/blob/main/Estimating%20Rare%20Losses%20with%20Monte%20Carlo%20Simulation.pdf) |

[Run the analytics projects locally](https://github.com/aknurrk/aknurrk/tree/main/examples#run-locally) · [Data sources](https://github.com/aknurrk/aknurrk/tree/main/examples#data-sources)

## What drove the November sales increase?

Returning buyers spent £158,857 more than in October. Sales to buyers first seen in November fell by £38,294. I built a [monthly sales dashboard](https://github.com/aknurrk/aknurrk/tree/main/examples/retention#monthly-sales-dashboard) to check how each group contributed to the change.

<picture>
  <source media="(max-width: 600px)" srcset="examples/retention/dashboard-mobile.png">
  <img src="examples/retention/dashboard.png" alt="November 2011 retail dashboard. Returning buyers spent £158,857 more and first-seen buyers spent £38,294 less than in October.">
</picture>

## When should a retailer send a reminder?

I used SQL window functions to group 541,909 transaction lines by each customer’s first recorded purchase. Customers who arrived late in the year had less time to return, so I used a Kaplan-Meier estimate to account for their shorter follow-up.

[![Estimated share of buyers who returned within 30, 60 and 90 days](https://raw.githubusercontent.com/aknurrk/aknurrk/main/examples/retention/repeat.svg)](https://github.com/aknurrk/aknurrk/tree/main/examples/retention)

An estimated 31.5% returned within 60 days. Even with a month of history, the model ranked future buyers only slightly better than chance. I’d test a day-30 reminder against a no-message group before using those scores to offer discounts.

[See the cohort query](https://github.com/aknurrk/aknurrk/blob/main/examples/retention/cohorts.sql) · [Review the time-based validation](https://github.com/aknurrk/aknurrk/tree/main/examples/retention#what-changes-after-a-month)

## University projects and research

### S&P 500 drawdowns

Our UIUC team studied how often the index could fall more than 10% from a previous peak within 20 trading days, even if it recovered by the end of the period. My contribution was to test the estimators in R on problems with known answers. I ran at least 500 replications per setting to check how sample size affected errors and confidence interval coverage.

[Original presentation](https://github.com/aknurrk/Monte-Carlo-Simulation/blob/main/Estimating%20Rare%20Losses%20with%20Monte%20Carlo%20Simulation.pdf) · [Separate Python experiments](https://github.com/aknurrk/Monte-Carlo-Simulation)

<details>
<summary>See the return distribution from the presentation</summary>

<img src="figures/daily-returns.svg" width="580" alt="Fitted distribution of S&P 500 daily log returns from slide four">

</details>

### Restaurant activity on Yelp

I compared three models for identifying restaurants in the longest-lived quarter of Yelp activity histories. Gradient boosting scored 0.836 test ROC-AUC, compared with 0.781 for logistic regression. A restaurant can stay open after its last review, so I analyzed closure separately.

[Slides](https://github.com/aknurrk/Business-Survival-Prediction/blob/main/Aknur_presentation.pdf) · [Report](https://github.com/aknurrk/Business-Survival-Prediction/blob/main/Final%20project%20analysis.pdf) · [Python example](https://github.com/aknurrk/Business-Survival-Prediction)

<img src="figures/yelp-checkins.svg" width="540" alt="Restaurant activity history versus check-ins in the first six months">

<details>
<summary>Book recommendations, digit recognition and numerical methods</summary>

### Book recommendations with FP-Growth

[View presentation (PDF)](https://github.com/aknurrk/Book-recommendation-system/blob/main/Book_Recommendation_Slides.pdf) · [Project files](https://github.com/aknurrk/Book-recommendation-system) · [Python notebook](https://github.com/aknurrk/Book-recommendation-system/blob/main/FP_Growth_Analysis.ipynb)

I implemented FP-Growth on five sample reading histories and checked the frequent item counts against direct enumeration. I then examined how a published Book-Crossing study measured ranking quality using hit rate and normalized discounted cumulative gain (NDCG).

The study reported a 19.9% hit rate at 10 recommendations, compared with 10% for random ranking. Only 49.25% of readers matched a rule, so I checked how counting unmatched readers as misses changed the reported hit rate.

[![Book recommendation benchmark from presentation slide 2](https://raw.githubusercontent.com/aknurrk/Book-recommendation-system/main/top-10-hit-rate.png)](https://github.com/aknurrk/Book-recommendation-system/blob/main/Book_Recommendation_Slides.pdf)

### Handwritten digit classification with singular value decomposition

[Python notebook](https://github.com/aknurrk/Singular-Value-Decomposition-Classification-MNIST/blob/main/Singular%20Value%20Decomposition%20Classification%20MNIST.ipynb) · [Results and reconstructions](https://github.com/aknurrk/Singular-Value-Decomposition-Classification-MNIST)

I used 1,000 MNIST training images per digit to learn ten separate subspaces. For each test image, I projected it onto each subspace and chose the digit with the smallest reconstruction error. With 20 singular vectors per digit, the classifier reached 95.18% test accuracy.

<img src="figures/mnist.svg" width="510" alt="Ten handwritten digits from the MNIST notebook">

### Numerical methods and classification

| [Least squares with QR decomposition](https://github.com/aknurrk/Least-Squares-and-QR-Decomposition/blob/main/Least%20Squares%20%26%20QR%20Decomposition.ipynb)<br><img src="figures/least-squares.svg" width="340" alt="Least squares with QR decomposition"> | [Gaussian kernel ridge regression](https://github.com/aknurrk/Ridge-Regression/blob/main/Ridge%20Regression.ipynb)<br><img src="figures/ridge.svg" width="340" alt="Gaussian kernel ridge regression"> |
|:---:|:---:|
| [Linear SVM decision boundary](https://github.com/aknurrk/Classification-and-Kernel-Methods/blob/main/Classification_and_kernel_methods.ipynb)<br><img src="figures/svm.svg" width="340" alt="Linear SVM decision boundary"> | [Two moons dataset for spectral clustering](https://github.com/aknurrk/Spectral-Clustering/blob/main/Spectral%20Clustering.ipynb)<br><img src="figures/spectral.svg" width="340" alt="Two moons dataset for spectral clustering"> |

### [Image reconstruction with SVD and CUR](https://github.com/aknurrk/CUR-Factorization/blob/main/The%20CUR%20factorization.ipynb)

<img src="figures/cur.svg" width="490" alt="Original grayscale image alongside its SVD and CUR approximations">

</details>

I studied mathematics at Nazarbayev University, where I worked on credit risk forecasting. I’m an AAUW International Fellow and co-authored a [paper on dimensional accuracy in 3D printing](https://doi.org/10.3390/polym16233311). At COUNTRY Financial, my teams placed first in the intern hackathon and case study competition.
