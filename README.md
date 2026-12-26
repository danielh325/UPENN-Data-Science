<div align="center">

# College Basketball Outcome Prediction

**A custom Elo rating system against regression, Bayesian and sequence models**

[Eunchan Hwang](https://eunchan.dev), Duke University · University of Pennsylvania data-science competition

<a href="https://github.com/danielh325/UPENN-Data-Science/releases/tag/v1.0.0"><img alt="Code: v1.0.0" src="https://img.shields.io/badge/Code-v1.0.0-2E7D32?style=flat-square"></a>
<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-6A1B9A?style=flat-square"></a>

<img src="docs/results.png" alt="Margin from the model against the actual margin for 5,219 games. The points follow the diagonal, with a typical error of 12.8 points." width="85%">

</div>

**In short:** a custom Elo rating system for college basketball, combined with regression on **5,219 games**. The repo also has a Bayesian model and an attention LSTM for the same data.

**Built with** Python · pandas · scikit-learn · PyMC · TensorFlow

## What is released

- [x] Elo ratings with linear regression
- [x] Bayesian model, attention LSTM and logistic-regression baseline
- [x] The competition's box-score data

## Results

| Model | Target | Typical error (RMSE) |
|---|---|---|
| Elo + linear regression (`linearReg.py`) | Home team's winning margin | 12.8 points |

This error is measured on the same games the regression was fitted to, although the script labels it "Validation". Treat it as a fit, not a forecast. The other models print their metrics when run, and no benchmark is recorded here.

## Method

1. **Elo ratings:** updated game by game in date order, weighted by margin of victory.
2. **Regression:** predicts the margin from the Elo difference and the two-point field goal difference.
3. **Bayesian model, LSTM and baseline (`python.py`):** a PyMC model, an LSTM with attention for team form, and logistic regression. They are judged on log loss, Brier score, ROC-AUC and calibration.

## Getting started

```bash
git clone https://github.com/danielh325/UPENN-Data-Science.git
cd UPENN-Data-Science
pip install -r requirements.txt
python linearReg.py     # under a minute
python python.py        # Bayesian model and LSTM, slower
```

## Project structure

```
linearReg.py       Elo ratings + linear regression
python.py          Bayesian model, attention LSTM and logistic baseline
mistralAI.py       small demo on simulated games
Bombaclatt.xlsx    competition box-score data
```

## Limitations

- The regression uses box-score numbers from the game it is predicting, so it explains results and cannot forecast future games.
- Every training row is a home game, so the regression cannot learn a home-court advantage and reports 0.

## Citation

```bibtex
@software{hwang2026basketball,
  author  = {Hwang, Eunchan},
  title   = {College Basketball Outcome Prediction with Elo, Bayesian and Sequence Models},
  year    = {2026},
  version = {1.0.0},
  url     = {https://github.com/danielh325/UPENN-Data-Science}
}
```

## License

[MIT](LICENSE) for the code. The box-score data belongs to the competition organizers.

---

<div align="center">

Questions or bugs? [Open an issue](https://github.com/danielh325/UPENN-Data-Science/issues). If this helped you, a star helps others find it.

**[Eunchan Hwang](https://eunchan.dev)** · BME + CS at Duke<br>
[GitHub](https://github.com/danielh325) · [LinkedIn](https://www.linkedin.com/in/eunchan-hwang) · [Google Scholar](https://scholar.google.com/citations?user=YrZVmdQAAAAJ) · [Email](mailto:eunchan.hwang@duke.edu)

</div>
