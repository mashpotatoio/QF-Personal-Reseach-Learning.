# Brownian motion and arithmetic Brownian motion

The synthetic study starts at 50 basis points, with drift 20 bp/year and volatility 40 bp per square root of a year. Independent Gaussian increments over 252 equal steps generate each of 100,000 one-year paths. NumPy default_rng uses seed 42. Run from the project root with `py -m experiments.abm`. The [numerical report](synthetic_results.json) and [figures](figures) are reproducible without market inputs.

Scaling a symmetric walk by the inverse square root of its step count gives terminal variance one. Gaussian Brownian increments have mean zero and variance equal to elapsed time. Independent increments after time s give Cov(W_s,W_t)=s for t ≥ s. Consequently X_t = 50 + 20t + 40W_t has mean 50 + 20t and variance 1600t. These assumptions permit negative spreads.

| One-year quantity | Analytical | Simulated |
|---|---:|---:|
| Mean, bp | 70 | 70.0562 |
| Variance, bp² | 1600 | 1606.46 |
| 5th percentile, bp | 4.2059 | 4.1690 |
| 95th percentile, bp | 135.7941 | 136.2799 |
| Probability below zero | 4.0059% | 3.9870% |

The mean has theoretical standard error 0.1265 bp. Reusing increments made Euler and exact values agree within 3.13 × 10⁻¹³ bp. Each Euler step integrates a constant drift and a constant multiple of the same Brownian increment. The quadratic-variation estimate converges in mean square: its measured RMS deviation from one fell from 0.7106 with four intervals to 0.0887 with 252. Monte Carlo prefixes share paths; error need not decrease at every prefix.

![Terminal distribution](figures/abm_terminal_distribution.png)

## Treasury data handoff

On 2026-12-20 the official FRED data listings returned dated observations and dot missing markers. The graph CSV route failed. The alternative URLs ending in .txt returned HTML with embedded dated records. Preserve the unmodified responses in ignored local data; redistribution permission has not been established. Input units are percentage points. Multiply by 100 to obtain basis points. No interpolation or market calibration entered the synthetic checkpoint.

| Series | Source | Local SHA-256 |
|---|---|---|
| 10-year minus 2-year | [FRED](https://fred.stlouisfed.org/data/T10Y2Y.txt) | 234D3077186360E430459DA2905CC2F92841B2BD4600B484A5AAE3D5AD2D1FD3 |
| 10-year minus 3-month | [FRED](https://fred.stlouisfed.org/data/T10Y3M.txt) | 79A2FA7D5D1042DDE2556937FF0301B1711931D76F35281DF12F0CF57F6C8904 |

Freeze calibration at 2010–2019 and evaluation at 2020–2025. Use 252 observed changes per year and horizons of 1, 5, 21 and 63 observations. The baseline is persistence. Today's FRED extract can incorporate historical revisions.

Run the [synthetic notebook](Simulation.ipynb) to reproduce the terminal controls interactively.

Academic review accepted the numerical checkpoint. The particularly small error in the 1,000-path prefix illustrates sampling variability. Historical model suitability is the question for the next checkpoint.

## Historical calibration, 2010–2019

Both FRED series supplied 2,501 observed levels and 2,500 successive changes. We excluded 107 dot markers from each series before differencing. A change spanning a holiday counts as one observation step. Actual elapsed time can therefore vary. Sample variances use the n−1 denominator. Skewness and excess kurtosis use standardized central moments.

| Spread | Annual drift (bp/year) | Annual volatility (bp/√year) | Excess kurtosis | Lag-one change correlation |
|---|---:|---:|---:|---:|
| 10-year minus 2-year | −24.39 | 55.79 | 1.91 | −0.025 |
| 10-year minus 3-month | −34.27 | 78.65 | 1.03 | −0.042 |

Both spreads narrowed over the calibration decade. Their mean changes depend directly on the first and last observed levels. Volatility also varied within the decade. For the 10-year minus 2-year spread, annualized volatility over 63 consecutive changes ranged from 22.53 to 129.50 bp/√year. Constant volatility and normal increments therefore deserve particular scrutiny in the forecast evaluation.

![Historical levels, changes, densities, normal quantiles, autocorrelation and rolling volatility](figures/treasury_calibration.png)

Run `py -m experiments.treasury_spreads` from the repository root against the verified local snapshots. The [calibration estimates](calibration.json) include change variance, extremes and the dates they occurred. The 2020–2025 evaluation period contributed no observations to these estimates.

The drift estimates have conventional standard errors of 17.71 and 24.97 bp/year assuming independent, identically distributed changes. The observed end-to-end changes of −242 and −340 bp reconcile exactly to the sums of changes. Small lag-one correlations in changes coexist with positive lag-one correlations in squared changes (0.201 and 0.142), consistent with large moves clustering in time. Of 2,500 changes in each series, 550 span more than one calendar day.

![Empirical distributions, squared-change autocorrelation and rolling parameter estimates](figures/treasury_stability.png)

The [held-out review](Phase_03C_review.md) compares ABM forecasts with persistence. All project figures are collected in [Simulation.ipynb](../Simulation.ipynb).

[Worked results notebook](Results.ipynb) — inputs, calculations and figure-by-figure explanations.
