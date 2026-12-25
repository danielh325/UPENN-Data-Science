<div align="center">

# College Basketball Outcome Prediction

**Elo ratings, regression, a Bayesian model and an attention LSTM, compared on the same games**

<img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white">
<img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white">
<img alt="TensorFlow" src="https://img.shields.io/badge/TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white">

[Portfolio](https://danielh325.github.io/eunchan/)

</div>

## Overview

Models that predict college basketball results from box-score data, built for a University of Pennsylvania data-science competition.

## Highlights

- **Custom Elo system** with a K-factor, home-court advantage and margin-of-victory weighting.
- Ratings update game by game in date order, so no future result leaks into training.
- Win probabilities are judged on **calibration** as well as accuracy.

## How it works

- **Elo + linear regression (`linearReg.py`):** predicts point margin from Elo differences and per-team box-score features (2PT and 3PT field goals, free throws, blocks and more).
- **Probabilistic and sequence models (`python.py`):** a Bayesian model in PyMC, an LSTM with attention for team form, and a logistic-regression baseline.
- **Evaluation:** RMSE for margins. Log loss, Brier score, accuracy, precision, recall, ROC-AUC and calibration plots for win probabilities.

## Tech stack

Python · pandas · NumPy · scikit-learn · PyMC · TensorFlow/Keras · matplotlib · seaborn

## Getting started

```bash
git clone https://github.com/danielh325/UPENN-Data-Science.git
cd UPENN-Data-Science
pip install pandas numpy openpyxl scikit-learn pymc tensorflow matplotlib seaborn
python linearReg.py
```

## Project structure

```
linearReg.py       Elo ratings + linear regression
python.py          Bayesian model, attention LSTM and logistic baseline
mistralAI.py       small demo on simulated games
Bombaclatt.xlsx    competition box-score data
```

## Limitations

Competition code. The scripts print and plot their results, and no benchmark numbers are recorded here.

---

<div align="center">

**Eunchan (Daniel) Hwang** · BME + CS at Duke

[Portfolio](https://danielh325.github.io/eunchan/) · [GitHub](https://github.com/danielh325) · [LinkedIn](https://www.linkedin.com/in/eunchan-hwang) · [Google Scholar](https://scholar.google.com/citations?user=YrZVmdQAAAAJ) · [Email](mailto:eunchan.hwang@duke.edu)

</div>
