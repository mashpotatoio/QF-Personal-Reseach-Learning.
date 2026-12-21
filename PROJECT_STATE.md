# Project state

Read [the handoff](HANDOFF.md) for current work and [the roadmap](ROADMAP.md) for sequencing. The last recorded research checkpoint is Phase 06B.

| Chapter | Evidence recorded in the repository |
| --- | --- |
| [01 · Forward pricing](01_Forward_Pricing_and_Arbitrage/README.md) | BTC dated futures evaluation closed. |
| [02 · Option pricing](02_Option_Pricing/README.md) | Binomial pricing and replication numerical checkpoint delivered. |
| [03 · Brownian motion and ABM](03_Brownian_Motion_and_ABM/README.md) | Synthetic benchmark, calibration and historical evaluation accepted. |
| [04 · GBM and risk](04_GBM_and_Risk_Analysis/README.md) | Apple GBM, Monte Carlo, VaR and expected shortfall checkpoint accepted. |
| [05 · OU](05_Ornstein_Uhlenbeck/README.md) | Synthetic recovery, Treasury spreads, yield levels and VIX reviewed through Phase 05C. |
| [06 · Merton](06_Merton_Jump_Diffusion/README.md) | Synthetic controls accepted. Bitcoin calibration ready for review. |

The [05C protocol](05_Ornstein_Uhlenbeck/Phase_05C_protocol.md) and [score table](05_Ornstein_Uhlenbeck/yields_vix_scores.csv) document the latest comparison. Persistence beat the 10-year yield OU model at 63 observations. The VIX estimates improved realized squared error, but the paired intervals included zero. These are previously recorded findings. Reproducing the historical run requires local snapshots.

Reserve 2024–2025 for a separately specified evaluation of the 2019–2023 BTCUSDT fit.
