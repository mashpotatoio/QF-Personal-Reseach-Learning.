# Forward pricing and arbitrage

How does financing affect a cash-and-carry spread? The [worked example](Theory_and_Derivation.md) and [experiment](../experiments/forward.py) evaluate one fully financed BTC paired with a short linear forward.

The calculation assumes a common spot and settlement benchmark, deterministic funding, zero income and no fees. Dated futures require separate treatment of margin funding, contract denomination and settlement.

## June 2025 historical pilot

The 2,095 positive-volume hourly pairs cover every pre-expiry hour ending from 1 April 01:00 to 27 June 07:00 UTC. Unadjusted spot and dated-futures closes were joined by completed interval without interpolation. The mean observed basis was 579.04 USDT/BTC. With hypothetical continuous funding of 5%, the mean gross financed spread was 18.99 USDT/BTC. Adding 10, 25 and 50 basis points of expiry-equivalent costs reduced the positive share from 55.94% to 19.81%, 0.38% and 0%, respectively.

![Hourly observed basis and spreads before and after 25 basis points of costs](figures/basis_and_carry.png)

At 08:00 UTC on 27 June the spot close proxy was 106,869.71 and the published delivery price was 107,046.10. The resulting settlement residual of -176.39 USDT/BTC applies to all entries in this single contract. Including it gives a mean of -157.40 USDT/BTC before trading costs. Hourly closes can reflect trades at different instants. The observations share one expiry and cannot be treated as independent trades. Funding, fees and fills are hypothetical. This descriptive pilot fits no parameters.

Reproduce from the repository root using the following commands.

```powershell
py -m pip install -r requirements.txt
py -m experiments.btc_dated_futures
py -m experiments.settlement_report
```

Source archives were retrieved on 20 December 2026 and verified against exchange SHA-256 checksums. Local manifests record exact URLs and retrieval times. Raw quotes are retained locally pending redistribution review. [Archive](https://data.binance.vision/) · [Expiry announcement](https://www.binance.com/en-ZA/support/announcement/detail/5d0f60e2ac3e447db8792f0502fb6aa3) · [Delivery prices](https://fapi.binance.com/futures/data/delivery-price?pair=BTCUSDT)

See the [reviewed June and September comparison](Quarterly_comparison.md) for the historical fee, quote-depth and settlement-window checks.

Read the [final evaluation](Final_results.md), [synthetic notebook](Simulation.ipynb) and [market notebook](Market_Application.ipynb).

[Worked results notebook](Results.ipynb) — inputs, calculations and figure-by-figure explanations.
