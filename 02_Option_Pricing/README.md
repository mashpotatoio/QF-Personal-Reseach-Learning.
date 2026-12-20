# Binomial option pricing

How much does it cost to construct a call payoff using stock and a bank account? With stock at 100, strike 100, up and down factors 1.2 and 0.9, and one-period bank growth 1.05, buy two-thirds of a share and borrow 57.142857. This costs 9.523810. At maturity the debt is 60. The hedge leaves 20 in the up state and zero in the down state.

| Claim | Price | Shares | Cash today | Down payoff | Up payoff |
|---|---:|---:|---:|---:|---:|
| Call | 9.523810 | 0.666667 | −57.142857 | 0 | 20 |
| Put | 4.761905 | −0.333333 | 38.095238 | 10 | 0 |

Expected physical call payoff takes the values 2, 6, 10, 14 and 18 at up probabilities 10%, 30%, 50%, 70% and 90%. The replicating cost is 9.523810 throughout. The assumed states and cash flows are identical across those five experiments.

![Physical and pricing probabilities](figures/physical_vs_risk_neutral.png)

With the same factors for **two annual periods**, the call is 13.605442 and the put is 4.308390. At the root the call hedge holds 0.698413 shares. After a down move it holds 0.296296 and after an up move it holds one share. Rebalancing uses the current portfolio value at the node. The tests check stock and bank cash flows on every outgoing branch.

![Two-period hedge](figures/dynamic_replication.png)

The convergence experiment instead holds maturity at **one year** and shrinks the time step. At 20% annual volatility, 5% continuous funding and zero dividends, the 1,000-step call is 10.448584 and put is 5.571527. Each differs from its analytical benchmark by about 0.0020 currency units per share. Odd and even trees can approach from opposite sides. Inputs are deterministic and synthetic. Frictionless rebalancing, known dynamics and constant rates are model assumptions.

Read the [derivation](Theory_and_Derivation.md), run the [notebook](Simulation.ipynb) or inspect the [convergence table](convergence.csv). From the project root run `py -m experiments.binomial`, `py -m experiments.option_pricing_figures` and `py -m unittest discover -s tests -v`.

Figures cover [payoff and profit](figures/option_payoff_profit.png), [one-period states](figures/one_period_tree.png), [replicating cash flows](figures/replicating_portfolio.png), [parity](figures/put_call_parity.png), [two-period states](figures/two_period_tree.png), [convergence](figures/binomial_convergence.png), [absolute error](figures/pricing_error.png) and [volatility sensitivity](figures/volatility_sensitivity.png).

The [reviewed lesson](Lesson.md) develops the replication and probability arguments and connects parity to the forward study.

[Worked results notebook](Results.ipynb) — inputs, calculations and figure-by-figure explanations.
