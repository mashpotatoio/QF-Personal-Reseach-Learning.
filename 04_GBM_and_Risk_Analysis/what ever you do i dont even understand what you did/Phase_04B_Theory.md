# Why might implied volatility improve a stock-price distribution?

These are independent derivations for Phase 04B, not a claim about lecture coverage or the owner's understanding. [Protocol](Phase_04B_Protocol.md) fixes the experiment; [conclusion notebook](Conclusion.ipynb) separates evidence from unanswered questions.

## From returns to a volatility estimate

For positive price observations P_i, define r_i = ln(P_i/P_(i-1)). Log returns add: ln(P_n/P_0) = sum r_i. A move from 100 to 102 has r=ln(1.02)=0.019803, whereas its simple return is 0.02. Here adjusted prices are total-return proxies, not option spot prices.

For n independent identically distributed returns with unknown mean, estimate a=sum(r_i)/n and s²=sum((r_i-a)²)/(n-1). To see the denominator, sum((r_i-a)²)=sum((r_i-m)²)-n(a-m)². Taking expectations gives n*v-v=(n-1)*v. Serial dependence and changing variance invalidate the simple iid justification; the formula remains a descriptive sample variance.

With 252 sessions/year, sigma_HV=sqrt(252)*s. Under independent increments with a constant variance, Var(sum of H returns)=H*s² and SD=sqrt(H)*s. Generally Var(sum)=H*v+2*sum_(k=1)^(H-1)(H-k)*Cov(r_i,r_(i+k)); square-root scaling needs those covariance terms to vanish and says nothing about Gaussian tails. For daily s=0.02, annual sigma=31.75%; a 21-session log-return SD is 9.17%, not a guaranteed realized volatility.

A rolling estimate at close i uses exactly the last L returns ending at i: s²_(i,L)=sum_(j=i-L+1)^i(r_j-a_(i,L))²/(L-1). L=20 responds quickly but is noisy; L=252 is smoother and slower. The fixed Phase 04 parameter is estimated once; a rolling estimate changes with information. Neither implies that future simulated volatility is itself stochastic.

EWMA instead weights squared returns geometrically, using zero daily mean: v_(i+1|i)=lambda*v_(i|i-1)+(1-lambda)*r_i². Expanding the recursion gives lambda^k times the initial value plus (1-lambda)*sum_(j=0)^(k-1)lambda^j*r_(i-j)². Lambda=.94 gives a weight half-life ln(.5)/ln(.94)=11.20 sessions. Initialize using the first 252 calibration squared returns. We freeze this estimate over each forecast horizon; forecasting a changing variance path would be a different model. A large shock increases EWMA immediately, but it does not prove the next horizon will be volatile.

Return autocorrelation tests linear dependence; squared-return autocorrelation diagnoses persistence in magnitudes. Excess kurtosis is E[(r-a)^4]/E[(r-a)^2]^2-3 (descriptive plug-in moments here). A normal Q-Q plot compares sorted standardized returns against normal plotting positions (i+.5)/n. Extreme deviations suggest tail misspecification; rolling variance and non-Gaussian shocks can both produce it. Sample ACFs are descriptive, not independent hypothesis tests across 30 lags.

## European option valuation under Q

Assume frictionless continuous trading, continuous dividend yield q, constant continuously compounded rate r, no jumps, and constant sigma. Under the risk-neutral measure Q, dS/S=(r-q)dt+sigma*dW_Q. This drift is a no-arbitrage pricing device; it is not a forecast of physical stock returns. For maturity T in ACT/365 years, discounted expected call payoff is C=e^(-rT) E_Q[(S_T-K)^+]. Let F=S_0*e^((r-q)T) and S_T=S_0*exp((r-q-sigma²/2)T+sigma*sqrt(T)*Z), Z standard normal. The exercise threshold is Z>-d2, with

    d1 = [ln(S_0/K)+(r-q+sigma²/2)T]/(sigma sqrt(T))
    d2 = d1 - sigma sqrt(T).

Integrating the strike term gives K*e^(-rT)*Phi(d2). Completing the square in e^(sigma sqrt(T) Z)*phi(Z) shifts the Gaussian threshold by sigma sqrt(T); the stock term becomes S_0*e^(-qT)*Phi(d1). Thus

    C = S_0 e^(-qT) Phi(d1) - K e^(-rT) Phi(d2)
    P = K e^(-rT) Phi(-d2) - S_0 e^(-qT) Phi(-d1).

Dividends reduce the prepaid-forward stock value, not the strike. Put-call parity is C-P=S_0 e^(-qT)-K e^(-rT). With S=K=100, r=.05, q=0, sigma=.20, T=1, call=10.45058 and put=5.57353 USD. As T→0 prices approach intrinsic value. As sigma→0 they approach discounted deterministic forward payoff. As sigma→infinity call approaches S_0 e^(-qT), put approaches K e^(-rT).

Differentiating and using S_0 e^(-qT) phi(d1)=K e^(-rT) phi(d2) cancels the derivative terms except

    Vega = dC/dsigma = dP/dsigma = S_0 e^(-qT) phi(d1) sqrt(T) > 0.

Vega is USD per volatility unit, so a one percentage-point move changes price approximately .01*Vega. Strict positivity establishes uniqueness for an interior European price, not stable identification. Delta sigma≈delta price/Vega: low vega at extreme moneyness or tiny maturity makes small quote errors imply large IV differences.

No-arbitrage European bounds are max(S e^(-qT)-K e^(-rT),0)≤C≤S e^(-qT) and the parity-reversed put bounds. The implementation rejects prices at numerical boundaries, expiry and failed finite brackets. It doubles a starting upper volatility up to 8 and uses Brent's bracketed method. It reports vega/low-vega status rather than claiming high precision from a tiny repricing residual. Newton's step sigma_new=sigma-(price(sigma)-mid)/Vega can jump negative or diverge when vega is small; it is not needed for robust inversion here. A recovered IV reprices its own quote by construction and does not validate a common-volatility model.

## American exercise and dividends

Standard AAPL equity options permit early exercise. European bounds/inversion are therefore only a diagnostic convention for these quotes. A CRR tree has u=e^(sigma sqrt(dt)), d=1/u, p_Q=(e^((r-q)dt)-d)/(u-d). Require 0<p_Q<1. At each node European continuation is e^(-r dt)*[(1-p_Q)V_down+p_Q V_up]; American value is max(continuation, immediate payoff). Consequently American value cannot be lower on the same tree. With no dividends and positive rates an American call has no early-exercise premium. Puts and dividend-paying calls can differ. Continuous-yield CRR does not model the discontinuity of dated cash dividends; convergence in steps is a numerical check, not proof of economically correct dividend assumptions. The synthetic put sensitivity explicitly reports prices and both inversions; no AAPL early-exercise premium is estimated.

## Horizon matching and the two clocks

At each maturity use x=ln(K/F), not raw strike, and interpolate total variance to x=0 only with bracketing strikes. For T1≤T≤T2, set w(T)=((T2-T)w1+(T-T1)w2)/(T2-T1), where wj=IV_j²*Tj; IV(T)=sqrt(w(T)/T). This preserves variance units and avoids arbitrary contract selection. It neither guarantees absence of static arbitrage over a full surface nor authorizes extrapolation. Mesh lines are interpolation; observed points must be marked separately.

For example, IV(.1)=20%, IV(.3)=40% imply w(.2)=.026, IV(.2)=36.06%, not the 30% obtained by interpolating IV itself. Historical annual variance contributes integrated variance v_HV=sigma_HV²*n/252; option IV contributes v_IV=IV²*elapsed_calendar_days/365. On a 30-day, 21-session interval, a 30% calendar IV has equivalent session annualized sigma=30%*sqrt((30/365)/(21/252))=29.79%. The equivalent value changes with the actual calendar/session ratio. Compare integrated variance on the same target dates. Rate and dividend inputs must be as of the quote timestamp; a Treasury yield needs documented maturity interpolation and compounding conversion before it becomes a BSM rate.

## Physical GBM forecasts

Under P, dS/S=mu dt+sigma dW_P, so exact log return is N(mu*t-v/2,v), with v the integrated variance. In the session model v=sigma²*t and t=n/252. This follows from Ito's correction d ln S=(mu-sigma²/2)dt+sigma dW. Holding mu fixed isolates dispersion. Holding the historical log-return mean fixed instead would silently change expected price when sigma changes.

    E_P[S_T]=S_0 exp(mu*t)
    Var_P[S_T]=S_0² exp(2mu*t) [exp(v)-1]
    quantile_p=S_0 exp(mu*t-v/2+sqrt(v)*Phi_inverse(p)).

The median decreases as variance rises at fixed price drift. Variance rises, but not every individual upper quantile increases for arbitrarily large variance. Lower-tail loss at threshold L follows Phi((ln((1-L)/1)-mu*t+v/2)/sqrt(v)); mean price does not summarize tail risk. The zero-price-drift sensitivity sets mu=0 and retains -v/2 in log drift. IV is measured under Q and contains insurance pricing and model effects; using it as P forecast variance is an empirical hypothesis, not a change to risk-neutral drift.

## Forecast scoring and inference

Realized annual quadratic variation is RV=252/n*sum r_j²; mean-centering a short horizon would change this target. Its square root is noisy realized volatility. Volatility bias is forecast minus realized. QLIKE=ln(forecast variance)+RV/forecast variance, smaller is better; negative values are possible and immaterial additive constants are omitted. Future IV is mapped to equivalent session annual variance w*252/n before scoring. A squared ATM IV is not a model-free risk-neutral expectation of integrated variance: it samples one strike and depends on the inversion model. The difference from subsequent RV mixes variance risk premium, sampling noise and model/measurement error.

For lognormal y with log-location ln(S_0)+mu*t-v/2, NLL=ln(y)+.5 ln(2*pi*v)+z²/2, z=(ln(y/S_0)-mu*t+v/2)/sqrt(v). PIT=Phi(z) should be marginally uniform for calibrated continuous forecasts, but overlapping PITs are dependent. For central interval [l,u] and error probability alpha, interval score=(u-l)+2/alpha*(l-y)1(y<l)+2/alpha*(y-u)1(y>u). It penalizes unnecessary width and misses. Coverage alone rewards excessively wide distributions.

Daily origins and multiweek targets share returns. Paired moving-block intervals resample the ordered difference in QLIKE, preserving local dependence. The prescribed 42-origin block at 30 days yields only about 11.5 blocks for 482 forecasts. This is a rough information diagnostic; block bootstrap validity is imperfect under nonstationarity and long dependence. Regime cuts are from calibration-only rolling volatility. No independent-sample standard errors, definitive superiority claims, or trading claims follow from these exploratory comparisons.

## Proposed extensions, not implemented

GARCH(1,1) adds conditional-variance persistence and mean reversion; deterministic time-dependent volatility handles a forecast variance curve but not random future variance. Local volatility can fit a cross-section with state-dependent diffusion, whereas Heston adds random variance and return/variance correlation. Variance risk premium estimation needs a broader option strip and matched realized variation, not just ATM IV. Earnings risk introduces scheduled jumps and possible IV collapse that a single lognormal diffusion cannot capture. These require separate approval and frozen designs. See [Chapter 02](../../02_Option_Pricing/README.md) and planned [Chapter 08](../../08_Black_Scholes_and_Greeks/).
