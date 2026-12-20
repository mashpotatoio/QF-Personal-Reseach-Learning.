# Phase 03C review package

Frozen 2010–2019 ABM coefficients were applied to 2020–2025 Treasury spreads. All eight full-sample squared-error comparisons favor persistence. Positive bias below means the realized spread exceeded the forecast. Funding, transactions and trade P&L do not enter this forecasting study.

## Point forecasts and paired losses

| Spread | H | N | MAE | RMSE | Bias | Persistence RMSE | OOS R² (%) | MSE gain ± HAC SE (bp²) |
|---|---|---|---|---|---|---|---|---|
| T10Y2Y | 1 | 1500 | 3.15 | 4.28 | 0.12 | 4.28 | -0.1 | -0.01 ± 0.02 |
| T10Y2Y | 5 | 1496 | 6.67 | 9.00 | 0.62 | 8.98 | -0.4 | -0.36 ± 0.41 |
| T10Y2Y | 21 | 1480 | 13.72 | 17.65 | 2.60 | 17.47 | -2.1 | -6.44 ± 6.90 |
| T10Y2Y | 63 | 1438 | 26.18 | 32.07 | 7.38 | 31.24 | -5.4 | -52.84 ± 67.36 |
| T10Y3M | 1 | 1500 | 4.57 | 6.18 | 0.15 | 6.18 | -0.1 | -0.02 ± 0.04 |
| T10Y3M | 5 | 1496 | 9.78 | 13.27 | 0.74 | 13.25 | -0.3 | -0.54 ± 0.89 |
| T10Y3M | 21 | 1480 | 22.21 | 30.04 | 3.21 | 29.87 | -1.1 | -10.16 ± 17.35 |
| T10Y3M | 63 | 1438 | 44.56 | 58.13 | 8.46 | 57.51 | -2.2 | -71.58 ± 175.06 |

Point errors are in bp. Gain is persistence squared error less ABM squared error. Bartlett Newey–West uses max(H−1,5) lags for overlapping forecasts. HAC intervals describe sampling uncertainty conditional on the historical design.

## Distribution and non-overlapping sensitivity

| Spread | H | 90% coverage (low/high misses, %) | 95% coverage (low/high misses, %) | Z mean / SD | PIT first / last decile (%) | Non-overlap N / R² (%) |
|---|---|---|---|---|---|---|
| T10Y2Y | 1 | 84.9 (7.1/7.9) | 89.1 (5.0/5.9) | 0.03 / 1.22 | 11.3 / 11.6 | 1500 / -0.1 |
| T10Y2Y | 5 | 86.8 (5.9/7.4) | 91.2 (3.7/5.1) | 0.08 / 1.14 | 9.8 / 13.1 | 300 / -0.5 |
| T10Y2Y | 21 | 84.9 (6.1/9.1) | 91.4 (2.9/5.7) | 0.16 / 1.08 | 10.4 / 14.2 | 71 / -1.9 |
| T10Y2Y | 63 | 85.5 (6.1/8.4) | 91.8 (2.5/5.7) | 0.26 / 1.12 | 11.3 / 16.1 | 23 / -4.6 |
| T10Y3M | 1 | 86.2 (6.8/7.0) | 89.7 (5.3/4.9) | 0.03 / 1.25 | 11.3 / 12.6 | 1500 / -0.1 |
| T10Y3M | 5 | 84.4 (7.7/8.0) | 91.3 (4.8/3.9) | 0.07 / 1.20 | 11.4 / 11.9 | 300 / -0.3 |
| T10Y3M | 21 | 82.2 (7.6/10.3) | 87.7 (5.5/6.8) | 0.14 / 1.32 | 11.6 / 15.6 | 71 / -1.1 |
| T10Y3M | 63 | 79.3 (9.5/11.2) | 84.6 (8.1/7.3) | 0.22 / 1.46 | 12.6 / 19.5 | 23 / -1.4 |

A calibrated PIT puts about 10% in each decile. The [full metrics](forecast_metrics.csv) include all ten bin counts, mean PIT, residual skewness and excess kurtosis, Gaussian negative log-likelihood, interval widths, relative RMSE and both probabilistic models. Zero-drift ABM supplies the persistence point forecast and the frozen ABM forecast variance.

## Annual performance

Entries below use the 21-observation horizon and target calendar year. The CSV contains every year and horizon.

| Year | 10Y–2Y R² (%) | 95% coverage (%) | 10Y–3M R² (%) | 95% coverage (%) |
|---|---|---|---|---|
| 2020 | -15.2 | 96.1 | -5.8 | 92.2 |
| 2021 | -1.0 | 92.4 | -9.6 | 96.4 |
| 2022 | 9.4 | 87.6 | 4.7 | 74.7 |
| 2023 | -2.5 | 79.6 | 2.4 | 86.4 |
| 2024 | -12.9 | 96.0 | -8.2 | 80.8 |
| 2025 | -15.0 | 97.2 | -8.6 | 96.0 |

## Reproduction and limits

Run `py -m experiments.treasury_evaluation` then `py -m unittest discover -s tests -v` from the project root. The first eligible origin is the calibration close of 2019-12-31. Each target follows its origin by exactly H valid observations. Non-overlap uses every Hth origin starting at that same close. Repeated forecasts share targets across horizons. One non-overlap offset, structural changes, observed-day gaps and the use of later FRED snapshots limit inference. Neither model was refitted. Fixed-parameter intervals exclude parameter uncertainty.

The local ignored ledger `data/phase03c_forecasts.csv` preserves origins, targets, levels, both forecasts, errors and forecast standard deviation for Phase 05. Retain the verified FRED snapshots to reproduce it. The nine evaluation figures appear with all earlier project figures in the [project Simulation notebook](../Simulation.ipynb). Independent academic review is pending identification of the replacement conversation.
