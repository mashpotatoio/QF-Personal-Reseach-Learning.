# Apple GBM and Monte Carlo risk

## Phase 04B: can one BSM volatility explain actual AAPL options?

[Conclusion notebook](Conclusion.ipynb) ? [Actual-quote application](Market_Application.ipynb) ? [Results](Phase_04B_Results.md) ? [Cross-sectional protocol](Phase_04B_Cross_Section_Protocol.md) ? [Theory](Phase_04B_Theory.md) ? [Data provenance](Phase_04B_Data.md).

Actual delayed Nasdaq quotes retain 97 calls and 86 puts. A common volatility of 22.25%, calibrated on 27 near-ATM calls, prices 25.71% of 70 separate calls within their bid?ask spreads (MAE USD 0.8346). The validation quotes' identified IV intervals have no joint intersection under the stated inputs. This challenges one constant European volatility for this snapshot. Missing quote timestamps, approximate carry inputs and American exercise prevent a stronger synchronized-market rejection. Individually inverted IVs are diagnostics, not validation.

The [earlier background material](<Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/README.md>) holds the off-focus historical forecasts and synthetic examples. Those results are not used as evidence for this market pricing conclusion. Original Phase 04 below remains unchanged. Related foundations: [Chapter 02](../02_Option_Pricing/README.md) and planned [Chapter 08](../08_Black_Scholes_and_Greeks/).

## Accepted Phase 04 checkpoint

The model estimates annualized volatility of 29.05% and GBM drift of 27.19% from 2,263 daily adjusted-close log returns in 2015–2023. The annualized log-return mean is 22.97%. Observed excess kurtosis was 5.40. A normal daily log-return model therefore misses a feature that matters for tail estimates.

With a fixed seed and 100,000 simulated paths, mean one-year wealth per initial dollar was 1.31339 versus the analytical 1.31248 (Monte Carlo standard error 0.00123). Euler and exact paths share the same daily shocks; their one-year root mean squared difference was 0.00521 per initial dollar. These are simulation checks conditional on the calibration parameters.

On 502 one-day forecasts in 2024–2025, seven losses exceeded 99% model VaR of 4.08%. Those seven losses averaged 5.64%, compared with modeled expected shortfall of 4.67%. Seven observations provide limited precision. At 252 sessions, none of 251 overlapping losses exceeded 99% VaR. The one-year mean forecast had RMSE of 45.87 adjusted dollars versus 34.42 for persistence. Overlap and the two-year test window limit long-horizon inference. The study estimates risk for a single historically selected asset and omits parameter uncertainty and trading costs.

[Preset protocol](Protocol.md) · [Calibration](calibration.json) · [Monte Carlo and analytical moments](simulation_checks.csv) · [All VaR and expected-shortfall results](risk_evaluation.csv) · [Project figures](../Simulation.ipynb)

## Reproduction

Run `py -m experiments.apple_gbm` and `py -m unittest discover -s tests -v` from the repository root. Source is the Yahoo Finance daily chart API, symbol AAPL, USD, regular sessions. We use the provider's adjusted close to reflect stock splits and cash dividends. Adjusted levels are total-return proxies on the snapshot scale. No interpolation, outlier removal or later refitting was applied. The source is a later snapshot, not a point-in-time vintage. Store the original response locally as `data/AAPL-2015-2025.json`. The loader checks SHA-256 79c254f2fba1d4e692da2ded09e19bc2ef96b1cfd491b4538f272771237a6ff0. Retrieved 2026-12-20. Redistribution rights unconfirmed; the response and forecast ledger stay outside Git. [Source request](https://query1.finance.yahoo.com/v8/finance/chart/AAPL?period1=1420070400&period2=1767225600&interval=1d&events=div%2Csplits&includeAdjustedClose=true)

Loss uses a positive sign for a decrease in wealth. Historical VaR uses the interpolated calibration loss quantile; historical expected shortfall integrates the worst requested fraction of empirical mass. Quantile breaches use strict inequalities. The GBM analytical calculation uses the lognormal lower wealth tail. All three methods use the same horizons and confidence levels. Empty realized-tail cells indicate zero breaches.

[Worked results notebook](Results.ipynb) — inputs, calculations and figure-by-figure explanations.

The partner independently verified the Phase 04 numerical checkpoint. A realized tail mean averages holdout losses strictly above the interpolated VaR threshold. Historical expected shortfall instead integrates the worst tail fraction of calibration losses, including fractional boundary mass. Ties or a threshold between observations can make the two conventions differ even on the same sample.
