# Optimisation des hyperparamètres des modèles de séries temporelles

**Mathematical Analysis, Bayesian Optimization & Computational Experiments**

## Overview

This project explores the optimization of hyperparameters for time series forecasting models through a comparative study of **ARIMA** and **LSTM**.

The main objective is to investigate how Bayesian Optimization can improve hyperparameter selection by using a probabilistic surrogate model and an acquisition function to guide the search process.

The practical application focuses on forecasting Microsoft's (MSFT) historical stock closing prices.

This work was carried out as a group academic project as part of the *Statistiques Multivariées et Séries Chronologiques* module.

## Objectives

- Study the theoretical foundations of time series analysis.
- Understand the mathematical principles behind ARIMA and LSTM models.
- Formulate hyperparameter optimization as a black-box optimization problem.
- Explore Bayesian Optimization using Gaussian Processes.
- Understand the Expected Improvement (EI) acquisition function.
- Compare ARIMA and LSTM forecasting performance on historical Microsoft stock data.

## Methodology

### 1. Time Series Forecasting Models

**ARIMA (AutoRegressive Integrated Moving Average)**

A statistical model combining autoregressive, differencing and moving-average components.

**LSTM (Long Short-Term Memory)**

A recurrent neural network architecture designed to capture temporal dependencies through its memory cell and three main gates.

### 2. Bayesian Hyperparameter Optimization

The optimization process is based on two main components:

- **Gaussian Process (GP):** A probabilistic surrogate model used to approximate the unknown objective function and estimate both its expected value and uncertainty.
- **Expected Improvement (EI):** An acquisition function balancing exploration and exploitation to select promising hyperparameter configurations.

The optimization problem is formulated as:

\[
\lambda^* = \arg\min_{\lambda} f(\lambda)
\]

Where \(f(\lambda)\) represents the forecasting error associated with a given hyperparameter configuration.

### 3. Computational Experiments

The experimental implementation applies Bayesian Optimization to both forecasting models:

- ARIMA: optimization of the autoregressive and moving-average orders.
- LSTM: optimization of hidden units, sequence length and learning rate.

The models are evaluated using RMSE, MAE and MAPE.

## Dataset

The practical application uses historical Microsoft stock market data.

| Property | Description |
|---|---|
| Asset | Microsoft (MSFT) |
| Target variable | Closing price (`close`) |
| Observations | 1,259 |
| Period | 2013-02-08 to 2018-02-07 |
| Training set | 80% (1,007 observations) |
| Test set | 20% (252 observations) |

The dataset is provided in `data/MicrosoftStock.csv`.

*Note: The original dataset provenance and redistribution license should be verified and documented before public redistribution.*

## Results

The reported experimental results are summarized below.

### Model Performance

| Metric | ARIMA(3,1,2) | LSTM |
|---|---:|---:|
| RMSE | 8.82 | 18.23 |
| MAE | 6.65 | 16.10 |
| MAPE | 8.19% | 20.59% |
| Validation RMSE | 1.22 | 5.50 |

### Selected Hyperparameters

**ARIMA**
- p = 3
- d = 1
- q = 2

**LSTM**
- Hidden units = 59
- Sequence length = 9
- Learning rate ≈ 0.0087

### Main Observation

According to the reported experiments, ARIMA achieved lower forecasting errors than LSTM across all three evaluation metrics on this dataset.

These results are specific to the dataset, implementation and experimental configuration used in this project. They should not be interpreted as a general superiority of ARIMA over LSTM.

## Visual Results

### Time Series Forecasting

![Time series forecasting results](results/figures/msft_timeseries_results.png)

### Performance Comparison

![Model performance comparison](results/figures/msft_metrics_comparison.png)

## Project Structure

```text
optimisation-hyperparametres-series-temporelles/
│
├── README.md
├── requirements.txt
│
├── code/
│   └── msft_timeseries_project.py
│
├── data/
│   └── MicrosoftStock.csv
│
├── presentation/
│   └── projet_final_compressed.pptx
│
├── report/
│   └── rapport.pdf
│
└── results/
    └── figures/
        ├── msft_timeseries_results.png
        └── msft_metrics_comparison.png
```

## Individual Contribution

My contribution to this group project focused on the theoretical, mathematical and academic presentation aspects.

**1. Introduction: Context and Problem Statement**
- Presentation of the project context and motivation.
- Explanation of the forecasting problem and project objectives.

**2. Hyperparameter Optimization**
- Mathematical formulation of the hyperparameter optimization problem.
- Explanation of Gaussian Processes as surrogate models.
- Mathematical derivation and demonstration of the Expected Improvement (EI) acquisition function.
- Step-by-step explanation of the Bayesian Optimization algorithm.
- Numerical examples and illustrations of the optimization process.

My role focused on theoretical understanding, mathematical demonstrations and academic presentation rather than Python code implementation.

## Technologies

- Python
- NumPy
- Pandas
- SciPy
- Matplotlib
- Time Series Analysis
- Bayesian Optimization
- Gaussian Processes
- Machine Learning

## Academic Context

| Item | Details |
|---|---|
| Institution | École Normale Supérieure de Tétouan |
| University | Université Abdelmalek Essaâdi |
| Program | Master Sciences des Données |
| Academic year | 2025–2026 |
| Semester | S2 – First-year Master's |
| Module | Statistiques Multivariées et Séries Chronologiques |
| Supervisor | Mohammed Lamarti Sefian |

**Project Team**
- Haoudi Tariq
- Abdelghani Elyagouti
- Youness Eddamej

## References

The following references are drawn from the academic report:

1. Jones, D. R., Schonlau, M., & Welch, W. J. (1998). *Efficient Global Optimization of Expensive Black-Box Functions*. Journal of Global Optimization.
2. Rasmussen, C. E., & Williams, C. K. I. (2006). *Gaussian Processes for Machine Learning*. MIT Press. https://gaussianprocess.org/gpml/
3. Brochu, E., Cora, V. M., & de Freitas, N. (2010). *A Tutorial on Bayesian Optimization of Expensive Cost Functions*. https://arxiv.org/abs/1012.2599
4. Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice (3rd ed.)*. https://otexts.com/fpp3/

For additional references, consult the complete academic report in `report/`.

---

**Academic group project — Master Sciences des Données, 2025–2026.**
