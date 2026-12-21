## Phase 06A — Frozen synthetic Merton jump-diffusion protocol

Run a synthetic, physical-measure experiment. Freeze the parameters and acceptance checks below before inspecting historical Bitcoin data.

**Model and parameters.** Set \(S_0=100\), annual expected price drift \(\mu=0.10\), diffusion volatility \(\sigma=0.45\), and jump intensity \(\lambda=3\) per year. Each jump multiplies price by \(e^Y\), where \(Y\sim N(-0.15,0.25^2)\). Draw the Brownian motion, Poisson process, and jump sizes independently. Define \(\kappa_J=E[e^Y-1]=e^{-0.15+0.25^2/2}-1\). For an interval of length \(\Delta\) years, the exact log increment is

\[
\Delta\log S
=(\mu-\lambda\kappa_J-\tfrac12\sigma^2)\Delta
+\sigma\sqrt{\Delta}\,Z+\sum_{j=1}^{N_\Delta}Y_j,
\qquad N_\Delta\sim\operatorname{Poisson}(\lambda\Delta).
\]

The compensator makes \(E[S_T]=S_0e^{\mu T}\). Report the compensated log drift separately from \(\mu\).

**Simulation and benchmark.** Use 100,000 independent paths, NumPy `default_rng(42)`, 252 steps per year, and horizons of 1, 5, 21, 63, and 252 steps. Use exact increments. Conditional on the step count \(n\), draw the aggregate jump as \(n(-0.15)+0.25\sqrt n\,Z_J\) with an independent normal. Couple the benchmark GBM through the same Brownian shocks, with the same \(S_0\) and \(\mu\). Match the annual log-return variance rate using \(\sigma_{\rm GBM}^2=\sigma^2+\lambda E[Y^2]\). This makes the tail comparison informative even when the models agree on expected price and log-return variance.

**Analytical controls and acceptance.**

- Derive the conditional normal law of \(\log(S_T/S_0)\) given \(N_T=n\), then form the Poisson-weighted mixture. Use it to compute the CDF and 95% and 99% VaR and expected shortfall for \(L=1-S_T/S_0\). Use truncated lognormal moments for expected shortfall and choose the Poisson cutoff so the omitted probability is below \(10^{-12}\).
- Verify the price mean and variance, log-return mean and variance, mean jump count, and zero-jump frequency at every horizon. Compare simulated estimates with analytical values using a **five Monte Carlo standard error** tolerance. Use analytical standard errors where available and report the method for variance estimates. Compare empirical VaR and expected shortfall with the mixture values using the same tolerance and standard errors estimated from 20 disjoint path batches. Record every discrepancy in standard-error units.
- Set \(\lambda=0\) in a separate control with the original diffusion volatility \(\sigma\). Require agreement with exact GBM paths under shared shocks to floating-point tolerance, and verify that the mixture reduces to the normal log-return law. Check positive finite prices, monotone CDF values, quantile inversion, and \(\mathrm{ES}_\alpha\geq\mathrm{VaR}_\alpha\). Acceptance depends on these checks, regardless of which model has higher risk at a given horizon.

**Figures and handoff.** Deliver paired representative paths with jump times marked, 21- and 252-step log-return distributions against analytical curves, and VaR and expected shortfall by horizon for both models. Include a worked mixture calculation and a table of analytical values, simulation estimates, and standard errors. Interpret the tail differences under the frozen synthetic parameters. Historical BTC fitting and evaluation belong to a separate checkpoint.

This is a read-only specification. No repository edits were made.
