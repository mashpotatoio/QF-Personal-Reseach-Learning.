# June and September 2025 delivery comparison

ChatGPT accepted the June mathematical pilot and reviewed the September replication. Financing and settlement explain different parts of the outcome. With both funding and fees held fixed, changing the spot liquidation benchmark changes the sign of September's mean.

| Measure, USDT per BTC unless indicated | June | September |
|---|---:|---:|
| Positive-volume hourly pairs | 2,095 | 2,095 |
| Gross spread after 5% financing | 18.99 | 227.70 |
| Final spot close minus delivery price | -176.39 | 270.32 |
| Settlement-adjusted mean before fees | -157.40 | 498.02 |
| Mean after illustrative fees | -466.13 | 160.87 |
| Positive hours after illustrative fees | 0% | 69.59% |
| Final 30-minute spot VWAP minus delivery price | -23.83 | -6.34 |
| Mean after fees using window VWAP, approximate | -313.72 | -115.51 |

![Hourly settlement and fee comparison](figures/quarterly_comparison.png)

Each contract uses completed hourly bars from the start of its calendar quarter through 07:00 UTC on expiry day. Both have all 2,095 expected hours. Settlement occurred at 08:00 UTC. The model finances one BTC and both entry fees at 5% continuous ACT/365. Spot entry and exit cost 10 bp in the scenario, futures entry and delivery cost 5 bp each. The exit fee uses the selected exit price. The comparison assumes linear contracts and omits margin funding and slippage. The two quarters contain two settlement events. Observation frequencies describe overlapping hypothetical entries.

The August 2025 taker program offered qualifying users 10%, 14% and 18% discounts. Applying those discounts only to futures entry fees from 12 August 07:00 UTC gives September means of +163.83, +165.01 and +166.20 with the final-close proxy. No account tier or commissions were observed. The exchange documents regular tier-based spot charges. A complete contemporaneous four-leg schedule was unavailable. [Spot program](https://www.binance.com/es/support/announcement/detail/be13a645cca643d28eab5b9b34f2dc36) · [Dated futures discount program](https://www.binance.com/en-NG/support/announcement/detail/bec831262e4b4a49b021e6f4030921be) · [September expiry](https://www.binance.com/en/support/announcement/detail/cfadaba578ab465b906a9e063b12f26f)

## Historical bid and ask check

On each first calendar day from April through September, sample the latest spot ask and dated futures bid received by each UTC hour from 01:00 through 23:00. Require a valid book and both recorder timestamps within five seconds of the decision. The one-hundredth BTC threshold tests displayed size. Results are scaled to USDT per BTC and include the final spot close proxy and illustrative fees.

| Quote sample | June | September |
|---|---:|---:|
| Candidate hours | 69 | 69 |
| Fresh positive-size pairs | 68 | 67 |
| Pairs showing at least 0.01 BTC on both sides | 44 | 35 |
| Mean net at that threshold | -421.46 | -103.85 |
| Same-hour candle mean on those observations | -421.88 | -98.78 |
| Hours showing one BTC on both sides | 0 | 0 |

September's quote-based mean fell 5.07 USDT/BTC below the matched candle mean. Most of the difference from the full-quarter +160.87 comes from selecting these dates and qualifying hours. The sample covers displayed entry liquidity only. The terminal sale still uses a proxy. No fills, deeper-book prices or latency outcomes were observed. [Historical spot quotes](https://docs.tardis.dev/historical-data-details/binance) · [Historical futures quotes](https://docs.tardis.dev/historical-data-details/binance-futures)

## Reproduction

From the project root, run the modules below in order. Quote data and exchange archives stay in ignored local storage. Data retrieved on 20 December 2026 use native USDT prices without corporate-action or roll adjustments. Minute VWAP divides aggregate quote volume by aggregate BTC volume from 07:30 inclusive to 08:00 exclusive. The three scripts reproduce the fee and financing scenarios, maturity buckets, quote comparisons and exit prices.

```powershell
py -m experiments.quarterly_comparison
py -m experiments.quote_audit
py -m experiments.settlement_window
py -m unittest discover -s tests -v
```
