# Phase 04B: what can the available evidence establish?

Historical AAPL volatility varies substantially and returns have heavy tails and clustered magnitudes. In the retrospective 2024–2025 extension, adaptive historical estimates do not uniformly improve forecasts relative to fixed Phase 04 volatility. Whether **option IV** improves either volatility or stock-price distribution forecasts remains unanswered: no authorized options history or synchronized current chain is available.

Read the [frozen protocol](Phase_04B_Protocol.md), [derivations](Phase_04B_Theory.md), [data availability](Phase_04B_Data.md), then [worked notebook](Market_Application.ipynb) and [conclusion](Conclusion.ipynb). This extends the original AAPL GBM without replacing its parameters, protocol or results. The old holdout was already examined in Phase 04; this is an exploratory extension.

## Primary historical comparison

| Model | Vol MAE (pp) | Vol RMSE (pp) | Bias (pp) | QLIKE | 95% coverage | Mean 95% width (USD) | NLL |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed | 8.92 | 12.76 | +3.64 | -1.5303 | 98.55% | 72.54 | 4.1664 |
| rolling60 | 9.90 | 15.01 | +0.93 | -1.4695 | 94.40% | 65.43 | 4.2542 |
| EWMA | 9.22 | 13.96 | +0.72 | -1.5102 | 94.61% | 64.84 | 4.2570 |
| rolling20 | 9.53 | 14.80 | +0.14 | -1.4222 | 92.12% | 63.43 | 4.3395 |
| rolling252 | 8.82 | 13.40 | -0.15 | -1.4249 | 93.78% | 63.80 | 4.2137 |

Volatility errors use annualized decimal volatility (table converted to percentage points); price widths and scores use adjusted USD on the snapshot scale. NLL is a price density score, not log-return NLL. All rows use identical origins, targets, physical drift and target definition. The evaluation CSV includes the mu=0 sensitivity, 7/60/90-day horizons, all interval levels, bias, QLIKE, NLL and separate tail rates. At mu=0, primary NLL is 4.1971/4.2760/4.2819 for fixed/rolling60/EWMA, versus 4.1664/4.2542/4.2570 at the calibration drift; this sample's ordering is unchanged, not a general endorsement of the estimated drift. Volatility scores are identical across drift sensitivities by construction. Only paired QLIKE has bootstrap intervals; the other metrics and regimes are descriptive.

## Evidence by figure

### Historical volatility

![historical_volatility](figures/phase_04b/historical_volatility.png)

The fixed calibration sigma is 29.05%. Over 2015–2025, trailing 20-session sigma ranges from 7.63% to 108.12%; a constant coefficient is a strong simplification. EWMA and rolling estimates adapt at different speeds. The vertical line marks the evaluation split, not a refitting date for the fixed model.

### Return diagnostics

![return_diagnostics](figures/phase_04b/return_diagnostics.png)

On 2,263 calibration returns, excess kurtosis is 5.40. Lag-one return ACF is -0.075, while squared-return ACF is 0.285. The Q-Q tails depart sharply from normality. This supports investigating volatility clustering without proving a particular stochastic-volatility model.

### Forecast diagnostics

![forecast_diagnostics](figures/phase_04b/forecast_diagnostics.png)

There are 482 matched primary forecasts. Fixed-volatility MAE is 8.92 annual percentage points versus 9.90 for rolling60 and 9.22 for EWMA. The rolling252 sensitivity has slightly lower MAE (8.82), but worse RMSE and QLIKE than fixed. PIT histograms are descriptive and dependent; the apparent ranking depends on the loss function.

### Coverage and uncertainty

![coverage_and_uncertainty](figures/phase_04b/coverage_and_uncertainty.png)

Fixed 95% intervals cover 98.55% of targets; rolling60 covers 94.40% and EWMA 94.61%. Fixed intervals are wider: mean 72.54 versus 65.43 and 64.84 adjusted USD. Rolling60 minus fixed QLIKE is +0.0608 with paired 95% interval [-0.0449, 0.2531]; EWMA is +0.0201 [-0.0653, 0.1667]. All four nonfixed intervals include zero. Forty-two-origin blocks give only 11.48 rough blocks, not 482 independent observations.

### Historical forecasts

![historical_forecasts](figures/phase_04b/historical_forecasts.png)

The black realized-volatility curve is aligned to its forecast origin for comparison, but uses subsequent returns and is unavailable at that origin. Forecasts span 18–22 sessions for a nominal 30-calendar-day horizon. Rolling60 lower/upper 2.5% exceedance rates are 4.36%/1.24%, indicating asymmetric misses in this sample. Its mean 95% interval score is 82.77 USD versus fixed 77.96 USD; improved nominal coverage alone does not establish better predictive distributions.

### Synthetic options

![synthetic_options](figures/phase_04b/synthetic_options.png)

SYNTHETIC only: four near-ATM calls fit one common sigma of 25.79%; 32 disjoint contracts test it. Validation MAE falls from 0.2503 USD using the historical reference sigma to 0.1620 USD with the common fit, but only 28.13% of common-fit prices lie within the invented spreads (historical reference: 31.25%). Lower aggregate price error can coexist with worse spread inclusion. The deliberately varying smile is not evidence about AAPL. ATM IV rises from about 24.79% at 14 days to 26.00% at 90 days by construction. Synthetic volume, open interest and timestamps are not fabricated; actual liquidity diagnostics remain blocked.

### Synthetic surface

![synthetic_surface](figures/phase_04b/synthetic_surface.png)

SYNTHETIC only: 36 invented contracts span strikes 80–120 USD and maturities 14/30/60/90 days. The formula imposes skew and curvature; dots are generated prices inverted to IV, and wire lines only connect those points. Exact individual repricing is an inversion control, not confirmation of a constant-sigma market model. No observed AAPL IV surface is available.

### Synthetic gbm

![synthetic_gbm](figures/phase_04b/synthetic_gbm.png)

SYNTHETIC only: 100,000 exact paths use seed 42, common shocks, 21 sessions and mu=27.19%. Every sigma has analytical terminal mean 102.29185 USD from spot 100. Changing sigma from 20% to 40% raises variance from 34.93694 to 140.44921 USD² and moves the median from 102.12150 to 101.61217 USD. MC means are within one standard error; saved quantiles and variances are compared with analytical values. These are illustrative dispersion choices, not an IV forecast or historical model-C evaluation.

### Historical gbm comparison

![historical_gbm_comparison](figures/phase_04b/historical_gbm_comparison.png)

Historical-origin control: at 2023-12-29, fixed, rolling60 and EWMA sigma are 29.05%, 15.56% and 13.42%. Target 2024-01-29 is 31 calendar days and 19 sessions later. With common shocks, 100,000 paths and the same physical drift, all analytical mean wealth values are 1.020713. Variances are .006650, .001905 and .001415 per initial dollar squared. Means, variances and 2.5/50/97.5% quantiles pass Monte Carlo checks. This is a matched historical conditional simulation, not a present-day forecast; it uses no IV.

## Regimes, exercise and limits

Calibration-only rolling60 regime thresholds are 21.12% and 29.53% annual volatility. Primary regime counts are 141/276/65 for low/middle/high. In the high regime, rolling60 MAE is 26.81 pp versus fixed 9.98 pp; in the low regime rolling60 improves MAE (5.62 versus 7.71 pp). These small, overlapping, endogenously selected groups show instability, not a reliable regime-trading rule. See phase_04b_regimes.csv.

The synthetic American put (S=100, K=120, r=4%, q=1%, T=.5, sigma=25%, 800 CRR steps) costs 20.61698 USD versus European 19.88069. European inversion of the American price gives 28.58424% versus American inversion 25.00000%. Continuous yield is an approximation to dated AAPL cash dividends. No American pricing advantage is established on market quotes.

Fixed physical drift remains 27.19% for the primary experiment and zero in a sensitivity. Neither is an option-pricing drift. Later adjusted history is not point-in-time data; daily squared returns omit intraday variation and short-horizon RV is noisy. No parameter uncertainty is propagated. A two-year sample, overlapping horizons, a large volatility episode and a historically selected stock limit inference. ATM IV is not a model-free variance-swap rate, and its difference from realized variance cannot alone identify the variance risk premium.

## Reproduction and blocked work

From the Git root, install requirements.txt with Python, then run:

```powershell
py "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code/apple_volatility.py"
py "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code/volatility_controls.py"
py "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code/phase04b_report.py"
py -m experiments.forward
py -m unittest discover -s tests -v
```

Use an installed Python executable in place of `py` if the launcher is broken. Historical reproduction needs the original ignored AAPL snapshot and its exact hash; synthetic controls and saved aggregate interpretation do not need market-data access. No market-data requests or purchases are performed by these commands. Raw prices and row-level ledgers remain local. The report builder executes new notebook code cells in order; it does not certify a Jupyter kernel or hosted Colab runtime.

Market chain diagnostics, quote-quality sensitivities, empirical option_pricing_metrics.csv, historical IV evaluation, and a timestamped current-market forecast are blocked. Next obtain a licensed synchronized snapshot or historical quote archive with rates, dividend assumptions and explicit derived-output rights. Adapt ingestion to its documented fields and freeze any protocol amendments before opening outcomes. Then construct horizon-matched IV and compare model C on the exact intersection of eligible observations. No paid access or future model extension has been authorized. GARCH, time-dependent GBM, local volatility, Heston, variance risk premium and earnings risk remain proposals in the theory file.
