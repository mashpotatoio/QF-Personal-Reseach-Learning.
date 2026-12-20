# Phase 01 results

ChatGPT reviewed the quote selection and settlement-window reconciliation. In September, restricting candle entries to the six-day study's qualifying September-quarter hours changed mean net by −259.65 USDT/BTC. Replacing the two entry closes with observed bid and ask on exactly those hours changed it by another −5.07. The [sequential audit](Quote_selection.md) shows which filters explain the difference. The local rejection ledger retains all 138 candidate hours.

We fixed the [revised liquidation rule](Frozen_method.md) before evaluating December. Across 2,071 December entries, the window VWAP was 88,795.20 and official delivery was 88,832.70 USDT/BTC. Average net was −219.21 and 15.35% of hypothetical entries were positive. December is one additional settlement event. At 60–90 days remaining its mean was +63.77, while the shorter buckets were negative. Neither a uniform sign across maturities nor a reliable trading rule follows from these observations.

| Expiry | Mean net, VWAP | Positive entries | Role |
|---|---:|---:|---|
| June | −313.72 | 0.00% | Pilot |
| September | −115.51 | 33.84% | Pilot replication |
| December | −219.21 | 15.35% | Chronological test of revised exit |

The [scenario statistics](scenario_statistics.csv) measure financed spread after aggregate entry-notional costs and before settlement. Episode lengths count contiguous positive hourly entries. The net results above instead apply individual fee legs and the terminal residual. There is no stochastic seed or fitted rate. Actual borrowing rates, commissions and realizable exit fills remain unknown.

![Historical price, net distributions and financing sensitivity](figures/contract_diagnostics.png)

Explore [synthetic break-even](figures/synthetic_break_even.png), [basis](figures/historical_basis.png), [annualized implied carry](figures/implied_carry.png), [maturity buckets](figures/maturity_analysis.png), [settlement residuals](figures/settlement_residual.png) and [positive frequency](figures/positive_frequency.png). Annualization suppresses observations below one day to avoid dividing by tiny tenors.

Run the market notebook after installing requirements. The six December hourly archives and one settlement-day minute archive use the same Binance sources, units, unchanged prices and checksum procedure as the pilots. Raw records stay local. [Contract archive](https://data.binance.vision/) · [Delivery convention](https://www.binance.com/en-AU/support/faq/detail/a3401595e1734084959c61491bc0dbe3)
