# Binomial option pricing

*Replication, risk-neutral valuation and the foundations of derivative pricing*

## 1. Introduction

Suppose a stock currently trades at $100. Over the next year, its price can either increase to $120 or decrease to $90.

An investor wishes to purchase a European call option with a strike price of $100.

How much should the investor pay today for this right?

Our first instinct might be to estimate the probability that the stock price will increase, calculate the expected option payoff and discount it to the present.

However, estimating the probability of future stock movements is difficult. Different investors may assign different probabilities to the same outcome.

The binomial option pricing model introduces a particularly powerful alternative. We can construct a portfolio of stocks and risk-free borrowing that reproduces the option's terminal payoff in every possible state.

Once we know the cost of constructing this portfolio, the no-arbitrage principle determines the option's fair price.

### Learning objectives

By the end of this chapter, we should be able to:

- Distinguish option payoffs from investment profits.
- Construct a replicating portfolio.
- Calculate the hedge ratio of a European option.
- Derive risk-neutral probabilities.
- Explain the relationship between replication and risk-neutral valuation.
- Price options through backward induction.
- Understand how discrete-time pricing connects to the Black–Scholes model.

---

## 2. Option Fundamentals

An option is a financial contract that grants its holder the right to transact in an underlying asset at a predetermined price.

The holder pays an initial premium to obtain this right. The option writer receives that premium and accepts the corresponding contractual obligation.

### 2.1 Call and put options

| Option | Holder's right | Writer's obligation |
|---|---|---|
| Call | Buy the underlying asset | Sell the underlying asset if exercised |
| Put | Sell the underlying asset | Buy the underlying asset if exercised |

For a European option, exercise occurs only at maturity.

Let:

- $S_0$ denote the current stock price.
- $S_T$ denote the stock price at maturity.
- $K$ denote the strike price.
- $T$ denote the maturity.
- $C_0$ denote the initial call premium.
- $P_0$ denote the initial put premium.

The terminal call payoff is

$$
C_T=\max(S_T-K,0)
$$

The terminal put payoff is

$$
P_T=\max(K-S_T,0)
$$

### 2.2 Payoff and profit

The payoff describes the contractual cash flow at expiration. Profit also accounts for the premium paid or received.

For a long call, ignoring financing for the moment,

$$
\text{Profit}=\max(S_T-K,0)-C_0
$$

For a short call,

$$
\text{Profit}=C_0-\max(S_T-K,0)
$$

When evaluating all cash flows at maturity, the premium must be accumulated at the applicable financing rate.

| Position | Expiry-equivalent profit |
|---|---|
| Long call | $\max(S_T-K,0)-C_0R$ |
| Short call | $C_0R-\max(S_T-K,0)$ |
| Long put | $\max(K-S_T,0)-P_0R$ |
| Short put | $P_0R-\max(K-S_T,0)$ |

Here $R$ is the gross risk-free growth factor over the option's lifetime.

**Figure 01 — Option payoff and profit diagrams**

The premium received by an option writer comes with a future obligation. Its economic profitability depends on the eventual payoff and the cost of managing that obligation.

---

## 3. The One-Period Binomial Model

The simplest binomial model assumes that the stock has two possible prices at the end of a single period.

$$
S_u=S_0u
$$

$$
S_d=S_0d
$$

where $u$ and $d$ represent the upward and downward price multipliers.

We adopt the following parameters.

| Parameter | Symbol | Value |
|---|---|---:|
| Initial stock price | $S_0$ | 100 |
| Strike price | $K$ | 100 |
| Up factor | $u$ | 1.20 |
| Down factor | $d$ | 0.90 |
| Risk-free growth | $R$ | 1.05 |
| Maturity | $T$ | 1 year |

The stock can therefore finish at either

$$
S_u=100(1.2)=120
$$

or

$$
S_d=100(0.9)=90
$$

The corresponding European call payoffs are

$$
C_u=\max(120-100,0)=20
$$

$$
C_d=\max(90-100,0)=0
$$

**Figure 02 — One-period stock and option price tree**

| State | Stock price | Call payoff | Put payoff |
|---|---:|---:|---:|
| Up | 120 | 20 | 0 |
| Down | 90 | 0 | 10 |

At this stage, the option's terminal payoffs are known in every modeled state. Its present value remains unknown.

---

## 4. Pricing Through Replication

Consider a portfolio containing:

- $\Delta$ shares of the underlying stock.
- $B_0$ invested in a risk-free account.

A negative value of $B_0$ represents borrowing.

We want this portfolio to produce exactly the same terminal cash flows as the call option.

The required number of shares is

$$
\Delta=\frac{C_u-C_d}{S_u-S_d}
$$

Substituting the numerical parameters,

$$
\Delta=\frac{20-0}{120-90}
=\frac23
$$

The required initial cash position is

$$
B_0=\frac{C_d-\Delta S_d}{R}
$$

$$
B_0=\frac{0-\frac23(90)}{1.05}
=-57.142857
$$

We therefore purchase two-thirds of a share and borrow approximately $57.14.

### 4.1 Initial portfolio cost

$$
C_0=\Delta S_0+B_0
$$

$$
C_0=\frac23(100)-57.142857
$$

$$
\boxed{C_0=9.523810}
$$

### 4.2 Terminal portfolio verification

| Component | Initial | Up state | Down state |
|---|---:|---:|---:|
| Stock position | 66.6667 | 80.00 | 60.00 |
| Cash position | −57.1429 | −60.00 | −60.00 |
| Portfolio value | 9.5238 | 20.00 | 0.00 |
| Call payoff | — | 20.00 | 0.00 |

**Figure 03 — Replicating portfolio**

The portfolio reproduces the call payoff in both possible terminal states.

Consequently, the no-arbitrage call premium is approximately $9.52.

If the option traded above this price, an investor could sell the option and purchase its replicating portfolio. If it traded below this price, the opposite transaction would generate an initial surplus under the model assumptions.

The detailed derivation is provided in `Theory_and_Derivation.md`.

---

## 5. Pricing Through Risk-Neutral Valuation

The same option can be priced using a probability measure constructed from observable market parameters.

The risk-neutral up probability is

$$
p^*=\frac{R-d}{u-d}
$$

For our example,

$$
p^*=\frac{1.05-0.90}{1.20-0.90}=0.5
$$

The risk-neutral expected terminal stock price is

$$
E^{\mathbb Q}[S_T]
=0.5(120)+0.5(90)=105
$$

Discounting this value gives

$$
\frac{105}{1.05}=100
$$

The discounted expected stock price equals today's stock price.

Applying the same valuation principle to the call option,

$$
C_0=\frac{E^{\mathbb Q}[C_T]}{R}
$$

$$
C_0=\frac{0.5(20)+0.5(0)}{1.05}
$$

$$
\boxed{C_0=9.523810}
$$

### Comparison of pricing methods

| Method | Call premium |
|---|---:|
| Replicating portfolio | 9.523810 |
| Risk-neutral valuation | 9.523810 |
| Absolute difference | 0.000000 |

Replication establishes the cost of reproducing the option payoff. Risk-neutral valuation expresses that same cost as a discounted expectation.

---

## 6. Physical vs Risk-Neutral Probability

One of the most important results of the binomial model is that we can determine a unique option price without specifying the physical probability of an upward stock movement.

Let $p$ represent the actual or assumed probability of an upward movement under the physical measure $\mathbb P$.

The physical expected call payoff is

$$
E^{\mathbb P}[C_T]
=pC_u+(1-p)C_d
$$

Holding the remaining model parameters fixed produces the following results.

| Physical up probability | Expected payoff | Discounted physical expectation | Fair premium |
|---:|---:|---:|---:|
| 0.10 | 2.00 | 1.9048 | 9.5238 |
| 0.30 | 6.00 | 5.7143 | 9.5238 |
| 0.50 | 10.00 | 9.5238 | 9.5238 |
| 0.70 | 14.00 | 13.3333 | 9.5238 |
| 0.90 | 18.00 | 17.1429 | 9.5238 |

**Figure 04 — Physical probability and risk-neutral valuation**

The physical expected payoff increases linearly with the probability of an upward movement.

The fair premium remains constant because the portfolio required to replicate the option remains unchanged.

This distinction is fundamental to quantitative finance.

| Physical measure $\mathbb P$ | Risk-neutral measure $\mathbb Q$ |
|---|---|
| Describes modeled real-world outcomes | Provides no-arbitrage valuation weights |
| Used in forecasting and risk analysis | Used in derivative pricing |
| Incorporates assumed expected returns | Makes discounted traded asset prices martingales under appropriate assumptions |
| May require historical estimation | Derived from market consistency in the complete binomial model |

The risk-neutral probability of 50% in this example should not be interpreted as a prediction that the stock has a 50% chance of increasing.

---

## 7. European Put and Put-Call Parity

The European put has terminal payoffs

$$
P_u=0,\qquad P_d=10
$$

Its risk-neutral value is

$$
P_0=\frac{0.5(0)+0.5(10)}{1.05}
$$

$$
\boxed{P_0=4.761905}
$$

The corresponding replicating portfolio contains

$$
\Delta_P=-\frac13
$$

and

$$
B_0=38.095238
$$

The negative delta represents a short stock position.

### Put-call parity

For European options on a non-dividend-paying stock,

$$
C_0-P_0=S_0-\frac{K}{R}
$$

Using the calculated premiums,

$$
9.523810-4.761905
=
100-\frac{100}{1.05}
$$

$$
\boxed{4.761905=4.761905}
$$

**Figure 05 — Put-call parity and equivalent terminal portfolios**

Put-call parity provides an independent consistency check on option prices. It also establishes a direct connection between option pricing and the forward pricing principles studied in Phase 01.

A long call combined with a short put produces the terminal payoff

$$
S_T-K
$$

which is identical to the payoff of a long forward contract with delivery price $K$.

---

## 8. Multi-Period Binomial Pricing

A single-period model allows us to hedge once at inception.

When multiple periods are introduced, the appropriate hedge changes as the stock price evolves.

Consider a two-year model using the same annual growth factors.

### Stock price tree

```mermaid
flowchart LR
    A["100"] --> B["120"]
    A --> C["90"]
    B --> D["144"]
    B --> E["108"]
    C --> E
    C --> F["81"]
```

The terminal call payoffs are

$$
C_{uu}=44,\qquad C_{ud}=8,\qquad C_{dd}=0
$$

Working backward through the tree,

$$
C_u=\frac{0.5(44)+0.5(8)}{1.05}
=24.761905
$$

$$
C_d=\frac{0.5(8)+0.5(0)}{1.05}
=3.809524
$$

At inception,

$$
C_0=\frac{0.5C_u+0.5C_d}{1.05}
$$

$$
\boxed{C_0=13.605442}
$$

**Figure 06 — Two-period option pricing through backward induction**

### Numerical results

| Node | Stock price | Call value |
|---|---:|---:|
| Initial | 100 | 13.605442 |
| Up | 120 | 24.761905 |
| Down | 90 | 3.809524 |
| Up–Up | 144 | 44.000000 |
| Up–Down | 108 | 8.000000 |
| Down–Down | 81 | 0.000000 |

The calculated European put premium is

$$
\boxed{P_0=4.308390}
$$

Both prices satisfy two-period put-call parity.

---

## 9. Dynamic Replication

At each nonterminal node, we calculate a new hedge ratio using the values of the two possible successor states.

| Node | Stock price | Call delta |
|---|---:|---:|
| Initial | 100 | 0.698413 |
| After upward movement | 120 | 1.000000 |
| After downward movement | 90 | 0.296296 |

**Figure 07 — Dynamic replication and hedge adjustment**

At inception, the replicating portfolio requires approximately 0.6984 shares.

If the stock increases to $120, the required position increases to one share. Both remaining terminal stock prices exceed the strike price, so the call payoff changes dollar-for-dollar with the stock throughout the remaining modeled states.

If the stock decreases to $90, the required hedge falls to approximately 0.2963 shares.

This illustrates why an option's delta changes over time and why maintaining a replicating portfolio requires rebalancing.

The stock purchases and sales are financed through changes in the portfolio's cash account. Under the frictionless model, no additional external capital is required.

This is the foundation of a **self-financing hedging strategy**.

---

## 10. The Cox–Ross–Rubinstein Model

The previous examples specified the upward and downward stock movements directly.

The Cox–Ross–Rubinstein model constructs these movements from the stock's volatility and the length of each time step.

Let

$$
\Delta t=\frac{T}{N}
$$

where $N$ is the number of time steps.

The price multipliers are

$$
u=e^{\sigma\sqrt{\Delta t}}
$$

$$
d=e^{-\sigma\sqrt{\Delta t}}
$$

The risk-neutral up probability is

$$
p^*=
\frac{e^{(r-q)\Delta t}-d}{u-d}
$$

where:

- $\sigma$ is annualized volatility.
- $r$ is the continuously compounded risk-free rate.
- $q$ is the continuous dividend yield.

Option values are calculated recursively.

$$
V_{i,j}
=
e^{-r\Delta t}
\left[
p^*V_{i+1,j+1}
+(1-p^*)V_{i+1,j}
\right]
$$

Increasing the number of steps produces a finer approximation to the underlying continuous-time price process.

---

## 11. Convergence Toward Black–Scholes

The convergence experiment uses a separate parameter set.

| Parameter | Value |
|---|---:|
| Initial stock price | 100 |
| Strike price | 100 |
| Annual volatility | 20% |
| Continuous risk-free rate | 5% |
| Dividend yield | 0% |
| Maturity | 1 year |
| Maximum steps | 1,000 |

The Black–Scholes model provides an analytical benchmark.

### Experimental results

| Option | CRR, 1,000 steps | Black–Scholes | Absolute error |
|---|---:|---:|---:|
| European call | 10.448584 | 10.450584 | 0.001999 |
| European put | 5.571527 | 5.573526 | 0.001999 |

**Figure 08 — Binomial price convergence**

**Figure 09 — Absolute pricing error**

The 1,000-step binomial model approximates the analytical European option prices with an absolute error below 0.002 per underlying share.

The convergence of binomial prices may oscillate as the number of steps changes. One reason is that the position of the strike relative to the terminal stock-price grid changes with the number of steps.

The numerical experiment establishes a connection between discrete-time replication and continuous-time derivative pricing.

A complete derivation of the Black–Scholes model will follow after developing the necessary stochastic calculus.

---

## 12. Model assumptions and limitations

| Assumption | Practical consequence |
|---|---|
| Two possible movements per step | Real prices can follow more complex paths |
| Frictionless trading | Transaction costs introduce hedging expenses |
| Fractional stock holdings | Actual position sizes may be constrained |
| Unrestricted borrowing and lending | Financing rates and availability can differ |
| Constant volatility in CRR | Actual volatility changes over time |
| Known interest rates | Market rates fluctuate |
| Perfect execution | Bid-ask spreads and slippage produce errors |
| Complete modeled market | Additional unhedgeable risks can prevent exact replication |

The binomial model provides a controlled environment for understanding derivative pricing. Its practical accuracy depends on how closely the underlying assumptions resemble the market being studied.

## 13. Key takeaways

1. An option premium can be determined through the cost of reproducing its terminal payoff.
2. The hedge ratio measures the stock exposure required for replication.
3. Risk-neutral probabilities arise from no-arbitrage conditions.
4. Physical expectations and derivative valuations serve different purposes.
5. Put-call parity connects options with forward contracts.
6. Multi-period replication requires dynamic hedging.
7. The CRR model connects discrete-time pricing with continuous-time option valuation.

