# Two-state valuation

Write S for today's positive stock price, u and d for its possible gross returns, and R for gross bank growth. Require d < R < u. Otherwise a stock and bank trade can create arbitrage in the assumed two-state economy. A European call pays max(S_T − K, 0) and a put pays max(K − S_T, 0). Profit at maturity subtracts the financed initial premium.

For a claim paying U or D, hold h shares and deposit B today. Solve hSu + BR = U and hSd + BR = D. Subtraction gives h = (U − D)/(S(u − d)). Substituting in the down equation gives B = (uD − dU)/(R(u − d)). With short sales, borrowing and frictionless trading, a claim and its replicating portfolio must have the same price. A price gap would fund a long position in the cheaper portfolio and a short position in the more expensive portfolio with identical maturity cash flows.

Collect the terms of hS + B to obtain [pU + (1 − p)D]/R with p = (R − d)/(u − d). This weight makes the discounted stock a martingale. It lies strictly between zero and one and is determined by tradable returns. A physical probability enters forecasts of payoff. It does not enter either hedge equation.

A long call and a bond paying K together deliver max(S_T,K), as do a long put and one share. Their initial costs therefore satisfy C − P = S − K/R for one period with zero dividends. Apply the same valuation at each successive pair of branches to price a multi-period European payoff. Since the old portfolio delivers the continuation value at each child, that value buys the new node hedge without an additional investment.

In the CRR experiment use time step T/N, up factor exp(σ√Δt), reciprocal down factor, growth exp((r−q)Δt) for the pricing probability and exp(−rΔt) for discounting. The educational stock-and-cash hedge tables use q=0. Backward induction with a rolling array uses linear memory. At zero volatility, discount the deterministic payoff directly. At expiry return intrinsic value.
