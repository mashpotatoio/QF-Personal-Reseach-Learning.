# Phase 04B verification record

Local verification on 2026-12-25. The owner subsequently authorized publication of the research, excluding AI instructions and local workflow notes. This record verifies implemented historical/synthetic stages, not market-IV efficacy.

## Repository and preservation

The active directory itself is the Git root, not a parent workspace; no nested quant-learning checkout exists. Branch main, initially clean, fetch/push URL `https://github.com/mashpotatoio/QF-Personal-Reseach-Learning..git`. A fetch succeeded, local main and origin/main had zero divergence, and remote HEAD was main at `8fb8639`. No publication was attempted. Existing phase protocols and research outcomes were not regenerated. The binomial pricer gained an optional American-exercise flag, with European behavior retained and regression-tested.

The 2,263 calibration returns, sigma .29049751720408457, mu .27191741093243366 and excess kurtosis 5.400919865277645 were reproduced from the hash-verified local input. Original Chapter 04 calibration, simulation/risk CSVs, notebooks, figures and apple_gbm.py remain unchanged. All original root Simulation.ipynb cells are semantically identical and remain in their original order; new Phase 04B cells are appended.

## Executed checks

- `experiments.apple_volatility`: completed, producing 40 aggregate rows (four horizons, five historical estimators, two drift settings), regime summary, historical figures and ignored local ledger. All compared models have matched dates at each horizon. No model C row is invented.
- `experiments.volatility_controls`: completed, synthetic only; common-vol calibration/validation split, European/American sensitivity and shared-shock exact GBM controls.
- `experiments.phase04b_report`: completed; generated Market_Application.ipynb, Conclusion.ipynb, report and root overview additions. Every new code cell executed in order with fresh notebook namespace in a fresh Python process. Saved outputs have no errors. A native Jupyter kernel and hosted Colab were not tested because nbformat/nbclient are not installed. No certification of those runtimes is claimed.
- `experiments.forward`: passed.
- `unittest discover -s tests -v`: all 41 tests passed, including 10 new Phase 04B tests. Controls cover independent BSM benchmark/put parity, monotonicity/vega, inverse round trips, low vega, short maturity/extreme strikes, boundary/invalid prices and failed brackets, American exercise, quote rejection, total-variance interpolation, calendar/session conversion, future-return perturbation, exact-time IV alignment, missing observations, no extrapolation, MC moments/quantiles, scoring calibration and deterministic bootstrap draws.

The exact `py` launcher commands could not run: the legacy launcher reports “No installed Python found.” Equivalent modules were run successfully with the installed Python 3.15 executable. No dependencies were changed to hide the launcher issue.

## Artifact review

All nine generated plots were visually inspected, including labels, horizon definitions, synthetic identification and uncertainty intervals. Every plot has a numerical interpretation in Phase_04B_Results.md and the application notebook. The root overview embeds selected plots, preserving its existing content. JSON structure, code-cell execution counts, attachment references, edited local links and metadata were checked. No restricted observation tables, credentials or local absolute paths were inserted in new notebooks. Raw data, forecast ledgers and local AI workflow notes remain ignored. No files are staged.

Repeated generation is checked for stable bytes in numerical results, figures and new notebooks. Git whitespace checks pass. Documentation and untracked additions were reviewed alongside the tracked diff. Publication follows the owner's explicit instruction; raw-data redistribution permission is not asserted, and raw data remain excluded.

## Checks blocked by data

No authorized historical/current AAPL option chain, synchronized underlying quote, point-in-time maturity-matched rate curve or dividend forecast is available. Therefore market quote alignment, empirical smile/surface, common-vol market validation, market American/European IV differences, liquidity-filter sensitivity, historical IV-versus-RV scores and an immutable current-market forecast cannot be verified. No market option_pricing_metrics.csv was created. No paid access, VIX substitution, retrospective current-IV forecasts or unrelated model extensions were used.
