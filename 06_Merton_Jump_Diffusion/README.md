# Merton jump diffusion

## 06B | How well does the model describe Bitcoin returns?

The fitted mixture captured more of the daily return distribution than the Gaussian benchmark on 1,826 BTCUSDT log returns from 2019 through 2023. Under a well-calibrated continuous distribution, each 1% tail would contain about 18 days. These are in-sample counts. Forecast performance remains untested.

| Model | Log likelihood | Below 1st percentile | Above 99th percentile |
|---|---:|---:|---:|
| Gaussian | 3472.36 | 31 | 37 |
| Merton | 3756.99 | 22 | 16 |

All six starts converged to the same likelihood without reaching a bound. The annual no-jump log drift was 0.2807 and diffusion volatility was 27.39%. The fitted log jump had mean 0.0925% and SD 4.037%. The Gaussian daily mean and SD were 0.1334% and 3.6133%.

![Log likelihood profile, PIT histogram and empirical tail frequencies](figures/btc_calibration.png)

The peak at 223 jumps per year is broad. Fixing intensity at 200 or 250 costs less than 0.35 log likelihood units after refitting. This sensitivity check gives no formal confidence interval. A constant-volatility model can absorb volatility clustering into frequent jumps. Even the near-unit posterior probabilities for the ten largest absolute returns cannot identify physical events.

The middle panel compares the fitted CDF values with a uniform density of one. The right panel compares observed frequencies with the diagonal for each tail. Neither diagnostic tests independence. Keep 2024–2025 separate until the evaluation protocol is fixed.

### Reproduction

Install dependencies with `py -m pip install -r requirements.txt`, then run `py -m experiments.btc_merton` from the root. The deterministic [fit](../experiments/btc_merton.py) follows the [frozen protocol](Calibration.md). See the [worked notebook](Results.ipynb) and [estimates, profile and extreme dates](btc_fit.json).

The [loader](../experiments/btc_daily.py) uses [Binance public spot klines](https://github.com/binance/binance-public-data), retrieved 2026-12-21. The [archive manifest](btc_sources.json) records URLs via base plus filename, SHA-256 and calendar checks. All 1,827 unadjusted UTC closes in USDT per BTC were present exactly once, including the December 31, 2018 lag. No filling or currency conversion. Compare hashes on rerun because archives may change. Redistribution rights for source prices were not established. Archives stay in ignored local storage.

## 06A | Does adding jumps change risk when log-return variance is held fixed?

This synthetic study compares a compensated physical-measure Merton process with a variance-matched GBM. Seed 42, 100,000 paths, five horizons and three independent sources of randomness are specified in the [frozen protocol](Protocol.md). All losses are fractions of initial wealth. At one session, analytical 99% expected shortfall was 20.73% with jumps and 10.77% under GBM; at one year it was 88.14% and 85.21%. These are consequences of the specified parameters, not estimates of historical Bitcoin risk.

The [worked results notebook](Results.ipynb) shows the conditional distribution, mixture tail integration, analytical moment checks, Monte Carlo uncertainty and figure generation. The [check table](synthetic_checks.csv) includes all 70 analytical targets, simulation estimates, standard errors and standardized differences. Run `py -m experiments.merton` and `py -m unittest discover -s tests -v` from the project root. No market data are required.
