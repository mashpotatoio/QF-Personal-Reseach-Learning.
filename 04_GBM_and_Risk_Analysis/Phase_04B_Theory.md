# Why does IV test the constant-volatility assumption?

The question is whether a single sigma in a European Black–Scholes–Merton model can explain different AAPL option contracts at one observation date. This is a cross-sectional pricing question, not a forecast of directional stock returns. See the [protocol](Phase_04B_Cross_Section_Protocol.md) and [actual-quote results](Phase_04B_Results.md).

Under the risk-neutral measure Q assume dS/S=(r-q)dt+sigma dW_Q, with constant continuously compounded rate r, dividend yield q and volatility sigma; T is ACT/365 years and prices are USD/share. The solution is S_T=S_0 exp((r-q-sigma²/2)T+sigma sqrt(T)Z), with standard normal Z. Discount the call payoff:

    C = exp(-rT) E_Q[(S_T-K)+].

The exercise threshold is Z>-d2. Integrating the strike part gives K exp(-rT) Phi(d2). In the stock part, completing the square shifts the normal density by sigma sqrt(T), giving S_0 exp(-qT) Phi(d1). Therefore

    d1 = [ln(S_0/K)+(r-q+sigma²/2)T] / (sigma sqrt(T))
    d2 = d1 - sigma sqrt(T)
    C = S_0 exp(-qT) Phi(d1) - K exp(-rT) Phi(d2)
    P = K exp(-rT) Phi(-d2) - S_0 exp(-qT) Phi(-d1).

Here Phi is the normal CDF. Risk-neutral drift r-q is a pricing device, not a physical-return estimate. Dividends reduce prepaid-forward stock value; they do not reduce the strike. With S=K=100, r=5%, q=0, sigma=20% and T=1, C=10.45058 and P=5.57353. As T tends to zero, price approaches intrinsic payoff. At sigma=0 it is the discounted deterministic forward payoff. Put–call parity is C-P=S exp(-qT)-K exp(-rT).

For calls the European bounds are max(S exp(-qT)-K exp(-rT),0) <= C <= S exp(-qT); put bounds follow by parity. Differentiating yields

    Vega = S exp(-qT) phi(d1) sqrt(T) > 0,

where phi is normal density. The derivative terms cancel because S exp(-qT) phi(d1)=K exp(-rT) phi(d2). Thus a strictly interior price has a unique finite IV. The solver expands a bracket then applies Brent's method, rejecting prices at unidentifiable boundaries. For small vega, delta sigma is approximately delta price/Vega, making quote noise important. Vega uses USD per unit sigma; a one-percentage-point sigma move contributes about .01*Vega USD.

If every contract obeys one sigma and inputs are correct and synchronized, every interval [IV(bid),IV(ask)] must contain a common value. The intersection exists exactly when max(IV_bid) <= min(IV_ask). An empty intersection proves incompatibility with those quote intervals under the stated European inputs, independent of the calibration optimizer. It is not a statistical rejection when quote times, dividend timing or exercise assumptions may be wrong. Individually inverting each midpoint and repricing it is an identity and cannot validate this hypothesis.

Fit a common sigma on near-ATM calibration contracts only; use other contracts for pricing MAE/RMSE, relative errors and spread inclusion. Compare a maturity-specific sigma fitted on the same calibration contracts to distinguish term variation from strike skew. Forward log-moneyness is ln(K/F), F=S exp((r-q)T); it compares strikes across maturities more coherently than K alone. For ATM interpolation use total variance w=IV²*T across bracketing strikes at fixed maturity; interpolate maturity in w, not raw IV, and never extrapolate an unsupported horizon.

Standard AAPL equity options allow American exercise. CRR uses u=exp(sigma sqrt(dt)), d=1/u and risk-neutral p=(exp((r-q)dt)-d)/(u-d). At each node compare discounted continuation with immediate payoff. This ensures American value is at least European value on the same tree. Discrete cash dividends are not represented exactly by continuous q; a small yield adjustment alone does not resolve every exercise-timing effect. European-inverted IV is therefore a diagnostic coordinate for these quotes. Compare CRR at the same common sigma and multiple step counts, without claiming that numerical convergence validates economic assumptions.

Original [Chapter 02 option pricing](../02_Option_Pricing/README.md) develops replication and CRR. Planned [Chapter 08](../08_Black_Scholes_and_Greeks/) covers further BSM/Greeks work. The [earlier background derivations](<Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/Phase_04B_Theory.md>) retain historical-volatility mechanics, physical GBM forecasting and proposed future extensions. None of those forecasting results establishes the cross-sectional pricing conclusion.
