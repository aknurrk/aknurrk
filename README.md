I’m a market analytics intern at COUNTRY Financial. I build models and dashboards for insurance teams. I’m also finishing my master’s in statistics at the University of Illinois Urbana-Champaign. I graduate in May 2027.

I studied mathematics at Nazarbayev University and previously worked on credit risk forecasting. I’m looking for full-time roles in data science, analytics and financial risk.

[LinkedIn](https://www.linkedin.com/in/aknurk/) · [Google Scholar](https://scholar.google.com/citations?user=Nh9kOBUAAAAJ&hl=en) · [Email](mailto:aknurkalilaeva@gmail.com)


## Statistical modeling and machine learning

### S&P 500 drawdown risk with Monte Carlo simulation

**[View presentation (PDF)](https://github.com/aknurrk/Monte-Carlo-Simulation/blob/main/Estimating%20Rare%20Losses%20with%20Monte%20Carlo%20Simulation.pdf)** · [Project files](https://github.com/aknurrk/Monte-Carlo-Simulation) · [Python simulation](https://github.com/aknurrk/Monte-Carlo-Simulation/blob/main/simulation.py)

In our study, we used historical S&P 500 prices and R to estimate the probability of a **peak-to-trough decline greater than 10% within 20 trading days**. We tracked each path’s running maximum so that a drop still counted even if the index recovered by day 20.

My part focused on how sample size affects estimator bias, variance, mean squared error and confidence interval coverage. I tested the methods on problems with known answers before we applied them to market data.

<img src="figures/daily-returns.svg" width="580" alt="Fitted normal distribution of S&P 500 daily log returns">

*Fitted distribution of daily log returns from the original study, slide 4.*

In a separate Python simulation, I compared standard Monte Carlo, antithetic pairs and importance sampling. I shifted the return distribution to generate more large losses, then weighted each path by its likelihood ratio. With **100,000 paths per method**, importance sampling reduced the standard error from **0.0660 to 0.0328 percentage points**. Antithetic pairs made little difference.


### Restaurant longevity and closure risk on Yelp

**[View presentation (PDF)](https://github.com/aknurrk/Business-Survival-Prediction/blob/main/Aknur_presentation.pdf)** · [Project files](https://github.com/aknurrk/Business-Survival-Prediction) · [Full report](https://github.com/aknurrk/Business-Survival-Prediction/blob/main/Final%20project%20analysis.pdf)

I used the time between a restaurant’s first and last recorded review or check-in to measure how long it stayed active on Yelp. I built features for early customer activity, local competition and pricing, then used principal component analysis and k-means to explore how restaurants grouped together.

Gradient boosting identified restaurants in the top quarter for recorded lifetime with a **test ROC-AUC of 0.836**, compared with 0.805 for random forest and 0.781 for logistic regression. I analyzed closure status separately because a restaurant can stay open long after its last review.

<img src="figures/yelp-checkins.svg" width="580" alt="Early check-ins and recorded business lifetime with a LOESS curve">

*Each point represents one business. The blue curve shows how recorded lifetime varied with check-ins in the first six months. From slide 10.*

### Book recommendations with FP-Growth

**[View presentation (PDF)](https://github.com/aknurrk/Book-recommendation-system/blob/main/Book_Recommendation_Slides.pdf)** · [Project files](https://github.com/aknurrk/Book-recommendation-system) · [Python notebook](https://github.com/aknurrk/Book-recommendation-system/blob/main/FP_Growth_Analysis.ipynb)

I implemented FP-Growth on five sample reading histories and checked the frequent item counts against direct enumeration. I then examined how a published Book-Crossing study measured ranking quality using hit rate and normalized discounted cumulative gain (NDCG).

The study reported a **19.9% hit rate at 10 recommendations**, compared with 10% for random ranking. Only 49.25% of readers matched a rule, so I checked how counting unmatched readers as misses changed the reported hit rate.

[![Book recommendation benchmark from presentation slide 2](https://raw.githubusercontent.com/aknurrk/Book-recommendation-system/main/top-10-hit-rate.png)](https://github.com/aknurrk/Book-recommendation-system/blob/main/Book_Recommendation_Slides.pdf)

### Handwritten digit classification with singular value decomposition

[Python notebook](https://github.com/aknurrk/Singular-Value-Decomposition-Classification-MNIST/blob/main/Singular%20Value%20Decomposition%20Classification%20MNIST.ipynb) · [Results and reconstructions](https://github.com/aknurrk/Singular-Value-Decomposition-Classification-MNIST)

I used 1,000 MNIST training images per digit to learn ten separate subspaces. For each test image, I projected it onto each subspace and chose the digit with the smallest reconstruction error. With **20 singular vectors per digit**, the classifier reached **95.18% test accuracy**.

<img src="figures/mnist.svg" width="510" alt="Ten handwritten digits from the MNIST notebook">

## Applied analytics

### [Credit card default risk](https://github.com/aknurrk/aknurrk/tree/main/examples/credit) · [Charts](examples/credit/figure.svg) · [Python](examples/credit/risk.py)

I compared logistic regression and gradient boosting on 30,000 credit card accounts from Taiwan. On 4,500 held-out accounts, **the highest-risk 10% included 312 of 995 defaults**. Boosting improved ROC-AUC from 0.773 to 0.790. I also checked calibration and estimated how higher default odds would affect losses under different assumptions.

### [Customer retention in online retail](https://github.com/aknurrk/aknurrk/tree/main/examples/retention) · [Cohort heatmap](examples/retention/figure.svg) · [SQL](examples/retention/cohorts.sql) · [Python](examples/retention/run.py)

I used SQL to turn 541,909 transaction lines into monthly customer cohorts. A Kaplan–Meier estimate put the **60-day repeat purchase rate at 31.5%**. I tested the models on later cohorts and found that even a month of purchase history gave only modest accuracy in ranking likely repeat buyers.

### [Cookie Cats A/B test](https://github.com/aknurrk/aknurrk/tree/main/examples/product) · [Charts](examples/product/figure.svg) · [Python](examples/product/experiment.py)

I analyzed an experiment with 90,189 players. **Day seven retention was 0.82 percentage points lower** for players assigned to the later gate. I checked the result with bootstrap intervals and adjusted for multiple comparisons. The group sizes also raised a question about the planned traffic split, which I’d verify before recommending a rollout.

[Data sources, setup and tests](examples/README.md) 

## More notebook figures

| [Least squares with QR decomposition](https://github.com/aknurrk/Least-Squares-and-QR-Decomposition/blob/main/Least%20Squares%20%26%20QR%20Decomposition.ipynb)<br><img src="figures/least-squares.svg" width="340" alt="Least squares with QR decomposition"> | [Gaussian kernel ridge regression](https://github.com/aknurrk/Ridge-Regression/blob/main/Ridge%20Regression.ipynb)<br><img src="figures/ridge.svg" width="340" alt="Gaussian kernel ridge regression"> |
|:---:|:---:|
| [Linear SVM decision boundary](https://github.com/aknurrk/Classification-and-Kernel-Methods/blob/main/Classification_and_kernel_methods.ipynb)<br><img src="figures/svm.svg" width="340" alt="Linear SVM decision boundary"> | [Two moons dataset for spectral clustering](https://github.com/aknurrk/Spectral-Clustering/blob/main/Spectral%20Clustering.ipynb)<br><img src="figures/spectral.svg" width="340" alt="Two moons dataset for spectral clustering"> |

### [Image reconstruction with SVD and CUR](https://github.com/aknurrk/CUR-Factorization/blob/main/The%20CUR%20factorization.ipynb)

<img src="figures/cur.svg" width="490" alt="Original grayscale image alongside its SVD and CUR approximations">

I use Python, R, SQL, PySpark and Tableau. I’m an AAUW International Fellow. At COUNTRY Financial, my teams won first place in the hackathon and the case competition.
