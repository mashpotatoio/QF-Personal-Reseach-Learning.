# Phase 06B | BTC calibration protocol

Frozen before retrieval. Use Binance spot BTCUSDT unadjusted UTC daily closes, December 31, 2018 as lag only through December 31, 2023. Reject missing, duplicate or invalid days. Fit daily natural log returns by end date, 365 days per year. Keep 2024 and 2025 sealed.

Assume independent increments. Given n Poisson arrivals at annual rate λ, the daily normal has mean a/365 + n j and variance σ²/365 + n d². Here a is annual no-jump log drift, σ annual diffusion volatility, j and d the mean and SD of one normal log jump. Sum counts 0 through 16 in log space. Use the Gaussian sample mean and population SD for the benchmark.

Maximize total log likelihood by bounded L-BFGS-B. Bounds in order (a, σ, λ, j, d) are [-10,10], [0.02,3], [0.01,365], [-0.5,0.5], [0.001,0.6]. Start at (0,0.4,λ,j,0.06) for every combination of λ in 5, 60, 200 and j in -0.03, 0.03. Keep best converged solution. Flag limits within 0.001 of normalized range. Profile λ at 1, 5, 10, 25, 50, 75, 100, 125, 150, 175, 200, 250, 300, 365 by refitting from the winner and both jump-mean starts. Report PIT, both 1% tails and posterior jump probabilities for the ten largest absolute returns. All diagnostics are in sample.
