# How well can five years of data identify a long-run level?

For both synthetic processes the true equilibrium is 50 bp. With speed 4/year, the middle 90% of fitted levels ranged from 44.39 to 55.12 bp. At 0.25/year, that range widened to −17.92 to 123.71 bp among 492 valid fits. Eight of 500 slow-case estimates had slopes outside the stationary OU mapping. Their original regression coefficients remain in the trial table.

[Worked results notebook](Results.ipynb) · [Frozen design](Protocol.md) · [Conditional moments](conditional_moments.csv) · [Stationarity check](stationarity.csv) · [Fit bias and dispersion](fit_summary.csv) · [All synthetic estimates](synthetic_fits.csv)

Run `py -m experiments.ou` and `py -m unittest discover -s tests -v` from the project root. All levels are synthetic basis points, the time step is 1/252 year, and the random seed is 42. The historical Treasury, yield and VIX checkpoint requires a separate specification.

Independent review accepted Phase 05A. The reported percentile ranges are Monte Carlo sampling ranges conditional on a compatible fit.

## Phase 05B historical comparison

The research partner accepted the matched Treasury experiment. At 63 observations OU reduced squared error versus persistence by 4.52% for 10Y–2Y and 3.10% for 10Y–3M. The largest absolute HAC gain statistic across both benchmarks and all horizons was 1.05. Nominal 95% intervals covered 89.7% and 81.6% at 63 observations. Half-lives and long-run levels are fixed calibration estimates. The intervals omit parameter uncertainty; HAC standard errors refer to average paired holdout losses.

Run `py -m experiments.treasury_ou` with the original private FRED snapshots and Phase 03C ledger present. The [notebook](Results.ipynb) reproduces the fit, forecast, scores and plot. [Calibration](treasury_fits.csv) · [Full, annual and non-overlapping metrics](treasury_scores.csv). Inputs and retrieval provenance are recorded in the [Treasury chapter](../03_Brownian_Motion_and_ABM/README.md). The matched ledger remains local in data/phase05b_forecasts.csv.

## Treasury yields and VIX

The partner accepted the frozen Phase 05C numerical checkpoint. At 63 observations the 10-year OU produced 59.90% higher mean squared error than persistence. Its paired HAC interval favored persistence. Both VIX fits reduced realized squared error by about 24%; their paired intervals included zero. Log-VIX improved 95% coverage to 90.90% from 88.46%.

Run `py -m experiments.yields_vix` using the three locally retained FRED snapshots and retrieval manifests. [Frozen protocol](Phase_05C_protocol.md) · [Worked notebook](Results.ipynb) · [Source and checksum manifest](yields_vix_sources.json) · [Full score table](yields_vix_scores.csv). Inputs were unadjusted published levels; redistribution rights remain unverified and the raw data and observation-level ledger stay local.
