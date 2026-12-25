<div align="center">

# College Basketball Outcome Prediction with Elo, Bayesian and Sequence Models

<a href="https://eunchan.dev"><b>Eunchan Hwang</b></a><br>
Duke University

**University of Pennsylvania data-science competition**

<a href="linearReg.py"><img alt="Python: 3" src="https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white"></a>
<a href="https://github.com/danielh325/UPENN-Data-Science/releases/tag/v1.0.0"><img alt="Code: v1.0.0" src="https://img.shields.io/badge/Code-v1.0.0-2E7D32?style=flat-square&logo=github&logoColor=white"></a>
<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-6A1B9A?style=flat-square"></a>

</div>

**In short:** a custom Elo rating system for college basketball, compared with regression, a Bayesian model and an attention LSTM on the same 5,219 games.

## News

- **2026-12-25** · Code release v1.0.0.

## What is released

- [x] Elo ratings with linear regression
- [x] Bayesian model, attention LSTM and logistic-regression baseline
- [x] The competition's box-score data

## Results

| Model | Target | RMSE |
|---|---|---|
| Elo + linear regression (`linearReg.py`) | Home team's winning margin | 12.8 points |

This error is measured on the same games the regression was fitted to, although the script labels it "Validation". Treat it as a fit, not a forecast. The other models print their metrics when run, and no benchmark is recorded here.

## Method

- **Elo ratings:** updated game by game in date order, weighted by margin of victory.
- **Regression:** predicts the margin from the Elo difference and the two-point field goal difference.
- **Bayesian model, LSTM and baseline (`python.py`):** a PyMC model, an LSTM with attention for team form, and logistic regression. They are judged on log loss, Brier score, ROC-AUC and calibration.

## Getting started

```bash
git clone https://github.com/danielh325/UPENN-Data-Science.git
cd UPENN-Data-Science
pip install -r requirements.txt
python linearReg.py     # under a minute
python python.py        # Bayesian model and LSTM, slower
```

## Repository structure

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

The code is released under the [MIT License](LICENSE). The box-score data belongs to the competition organizers.

## Contact

Questions and bug reports are welcome in [Issues](https://github.com/danielh325/UPENN-Data-Science/issues), or email [eunchan.hwang@duke.edu](mailto:eunchan.hwang@duke.edu). If this work helps yours, a star helps other people find it.

---

<div align="center">

**Eunchan (Daniel) Hwang** · BME + CS at Duke

[Portfolio](https://eunchan.dev) · [GitHub](https://github.com/danielh325) · [LinkedIn](https://www.linkedin.com/in/eunchan-hwang) · [Google Scholar](https://scholar.google.com/citations?user=YrZVmdQAAAAJ) · [Email](mailto:eunchan.hwang@duke.edu)

</div>
