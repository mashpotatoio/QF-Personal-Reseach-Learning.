# Quantitative Finance — Personal Research & Learning

## About This Repository

This repository is a collection of my personal notes, research, and coding experiments in quantitative finance. It brings together concepts from my studies, independent learning, and topics that I find particularly interesting in financial mathematics and quantitative trading.

Rather than focusing solely on theoretical concepts, I aim to connect mathematics, statistics, and programming with practical financial applications through simulations, numerical experiments, and historical market data.

## Topics Covered

- Financial Mathematics and Mathematical Foundations
- Forward Pricing and Arbitrage
- Option Pricing and Portfolio Replication
- Brownian Motion and Arithmetic Brownian Motion
- Geometric Brownian Motion and Risk Analysis
- Ornstein–Uhlenbeck Process and Mean Reversion
- Merton Jump Diffusion Model
- Forward Price Dynamics
- Black–Scholes Model and Delta Hedging

## Research Approach

Each topic may include mathematical derivations, Python implementations, numerical simulations, historical market applications, model evaluation, and discussions of assumptions and limitations.

The main objective is to understand not only how financial models work, but also when they are useful, where they fail, and how their theoretical assumptions compare with actual market behaviour.

## Work in Progress

This repository is an ongoing personal learning project. Its contents will continue to evolve as I explore new topics, improve my understanding, and revisit previous experiments.

Some implementations and findings may be incomplete or subject to revision.

## Disclaimer

All materials in this repository are intended solely for educational and personal research purposes.

Nothing in this repository constitutes financial, investment, or trading advice. The models, simulations, and historical results presented here do not guarantee future performance and should not be relied upon for investment decisions.

Any errors, limitations, or interpretations are my own.

-------------------------------------------------------------------------------

Start with [forward pricing and arbitrage](01_Forward_Pricing_and_Arbitrage/README.md). The [roadmap](ROADMAP.md) and [chapter template](templates/Chapter.md) track the research workflow.

Run from the project root with Python 3.

```powershell
py -m experiments.forward
py -m unittest discover -s tests -v
```


Continue to [binomial option pricing](02_Option_Pricing/README.md) after the [Phase 01 evaluation](01_Forward_Pricing_and_Arbitrage/Final_results.md).

[Brownian motion and ABM](03_Brownian_Motion_and_ABM/README.md) develops the synthetic spread benchmark.

[Compact project state](PROJECT_STATE.md) · [Simulation figures](Simulation.ipynb) · [Phase 03C review](03_Brownian_Motion_and_ABM/Phase_03C_review.md)

[Apple GBM and Monte Carlo risk](04_GBM_and_Risk_Analysis/README.md)

[Phase 04B: can constant BSM volatility explain AAPL option prices?](04_GBM_and_Risk_Analysis/Phase_04B_Results.md) — actual delayed quotes, disjoint-contract pricing tests and observed IV skew/term structure, with synchronization limitations. [Conclusion notebook](04_GBM_and_Risk_Analysis/Conclusion.ipynb).

[Phase 05 mean reversion and synthetic parameter recovery](05_Ornstein_Uhlenbeck/README.md)

[Phase 06 Merton jump diffusion and Bitcoin calibration](06_Merton_Jump_Diffusion/README.md)
