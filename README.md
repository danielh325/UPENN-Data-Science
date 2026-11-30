# Basketball Game Outcome Prediction (UPenn Data Science competition)

Models that predict college basketball game outcomes from box-score data. Built for a University of Pennsylvania data-science competition.

## Approach
- **Custom Elo rating system** (`linearReg.py`): team ratings with a K-factor, a home-court advantage term and margin-of-victory weighting. Ratings are updated game by game in date order, so no future information leaks into training.
- **Elo + linear regression:** predicts point margin from Elo differences and per-team box-score features (2PT and 3PT field goals made, free throws, blocks, and so on).
- **Probabilistic and sequence models** (`python.py`):
  - A Bayesian model in **PyMC**.
  - An **LSTM with attention** in Keras for team-form sequences.
  - A logistic-regression baseline.
- **Evaluation:** RMSE for margins; log loss, Brier score, accuracy, precision/recall, ROC-AUC and calibration plots for win probabilities.

## Tech stack
Python · pandas · NumPy · scikit-learn · PyMC · TensorFlow/Keras · matplotlib · seaborn
