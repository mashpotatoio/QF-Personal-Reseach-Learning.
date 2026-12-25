# Can one Black–Scholes volatility explain AAPL option prices?

**Under the stated inputs, one common European BSM volatility cannot fit all selected bid–ask intervals in this actual delayed-market snapshot.** IV varies across strikes and maturities. This supports using constant volatility as a simplifying approximation, rather than treating it as an exact description of the observed cross-section.

This is conditional evidence: Nasdaq supplies no contract quote timestamps, so quote synchronization cannot be established. Rate and dividend inputs are approximations, and AAPL options permit American exercise. The study does not isolate which limitation causes every pricing error and does not establish a synchronized statistical rejection of BSM.

The data are actual market bid/ask observations, **not synthetic option prices**. Stock reference: December 24, 2026, USD 345.67. Of 588 returned rows (including expiry headings), filters retain 97 calls and 86 puts across seven usable expirations. Fit 22.25% on 27 near-ATM calls and evaluate 70 separate calls. Puts are a separate validation diagnostic and are never used in the fit.

## Disjoint-contract pricing results

| Validation set | Model | n | MAE (USD) | RMSE (USD) | Mean absolute error / spread | Within spread |
|---|---|---:|---:|---:|---:|---:|
| call | Historical reference BSM | 70 | 1.9801 | 2.2844 | 10.477 | 20.00% |
| call | Common volatility BSM | 70 | 0.8346 | 1.0916 | 3.057 | 25.71% |
| call | Maturity-specific BSM | 70 | 0.5576 | 0.6787 | 1.887 | 28.57% |
| call | Common volatility American CRR | 70 | 0.8346 | 1.0916 | 3.057 | 25.71% |
| put | Historical reference BSM | 86 | 1.6020 | 1.9401 | 6.642 | 2.33% |
| put | Common volatility BSM | 86 | 0.9414 | 1.2005 | 4.116 | 6.98% |
| put | Maturity-specific BSM | 86 | 0.5128 | 0.6731 | 3.369 | 26.74% |
| put | Common volatility American CRR | 86 | 0.8664 | 1.1253 | 4.041 | 11.63% |

## Is a common sigma compatible with the quoted spreads?

For each quote invert bid and ask to an allowable volatility interval. Because European option price increases with sigma, a common sigma can price every interval only if max(bid IV) <= min(ask IV). This tests feasibility over all sigma values; it does not merely test whether one particular numerical optimizer found a good fit.

Among 63 validation calls with both endpoint IVs identified, max(bid IV)=28.7595% and min(ask IV)=15.1029%. Their intersection is empty. Seven other validation calls have boundary/nonidentified endpoint inversions and are not silently assigned precise intervals. Removing low-vega or unsynchronized problems would require separately specified checks; one selected call is flagged low vega.

Within maturity, six of the seven expiry subsets also have empty intersections; the remaining subset has only one validation quote and is uninformative about skew. Thus maturity differences alone do not explain all the mismatch. This is a deterministic inconsistency under the assumed inputs, not a p-value or evidence that the quotes were simultaneously executable.

The intersection remains empty in all 12 predefined scenarios, including spot +/-0.5%, rates +/-100bp, zero/doubled dividend yield, valuation one day earlier, spread cutoffs 10%/30% and open-interest cutoffs 50/200. Spot scenarios change fitted sigma to 24.45%/20.00%; input uncertainty matters. These one-at-a-time scenarios are not a joint robust optimization and cannot bound unknown quote staleness.

## Does American exercise resolve it?

The common-volatility American CRR call result is nearly the same as European BSM; inspect the metrics table for the exact inclusion rate and error. For puts, American CRR reduces MAE from USD 0.9414 to USD 0.8664, but only 11.63% fall within the quoted spreads. This is not a separately optimized American model: it uses the European-calibrated common sigma to isolate the exercise adjustment. Continuous dividend yield does not represent dated cash-dividend jumps.

Mean absolute 400-versus-800-step price differences are USD 0.00205 for calls and USD 0.00187 for puts; maxima are USD 0.01084/0.01007. These are numerical convergence diagnostics, not bounds on model error. The data do not establish that all deviations come from volatility rather than exercise, dividends, carry or synchronization.

## Market iv smiles

![market_iv_smiles](figures/phase_04b_market/market_iv_smiles.png)

Across 97 selected calls, midpoint European IV ranges from 14.08% to 32.35%. Each point is an observed bid–ask midpoint inverted through BSM, and each vertical segment is the corresponding bid/ask IV interval where both inversions are identified. The horizontal 22.25% line is fitted only on 27 near-ATM calls. Systematic downward skew in several expiries challenges the flat-sigma cross-section. IV is a model coordinate; these inversions are not themselves pricing validation. Missing segments denote boundary/nonidentified inversions, not zero uncertainty.

## Market term and residuals

![market_term_and_residuals](figures/phase_04b_market/market_term_and_residuals.png)

Strike-interpolated ATM IV rises from about 14.3% at 11 days to 24.9% at 57 days, then is about 24.7% at 85 days. ATM points require bracketing strikes; line segments only connect maturities and are not additional quotes. The right panel uses only 70 validation calls. The common fit is inside 18 spreads (25.71%); errors average 3.057 full spreads in absolute value. Term variation explains part of the mismatch, but the maturity-specific model still misses many spreads. No single short-dated IV should be applied to every maturity.

## Market iv surface

![market_iv_surface](figures/phase_04b_market/market_iv_surface.png)

The 97 points are actual quote-implied IVs at seven expiries. The translucent triangular mesh is interpolation between those points, not additional market observations or an arbitrage-free fitted surface. The 14.08%–32.35% span reflects strike and maturity variation plus potential quote/model-input error. This visualization summarizes the common-volatility problem; it does not validate a local-volatility model.

## Market prices and errors

![market_prices_and_errors](figures/phase_04b_market/market_prices_and_errors.png)

Common-volatility BSM validation-call MAE is USD 0.8346 and RMSE USD 1.0916, versus USD 1.9801 and USD 2.2844 at the 29.05% historical reference sigma. Maturity-specific fits reduce MAE to USD 0.5576, but do not eliminate strike-dependent residuals. The diagonal comparison can visually hide economically meaningful errors; bid–ask-scaled errors in the preceding figure provide the relevant quote benchmark.

## Inputs, reproduction and limits

Read the [pre-fit cross-sectional protocol](Phase_04B_Cross_Section_Protocol.md), [pricing derivation](Phase_04B_Theory.md) and [data provenance](Phase_04B_Data.md). The source manifest and SHA-256 values are in option_cross_section_summary.json. Raw Nasdaq responses, rate-page observations and contract ledgers remain local under data/phase04b/. This protects the raw dataset; no unrestricted data-redistribution license is asserted.

Rates are lagged Treasury constant-maturity par-yield proxies read from FRED for 2026-12-22, released December 23: 1/3/6-month yields 4.34%/4.45%/4.65%. Interpolate annual par yields by maturity (flat below one month) and convert r=2*ln(1+y/2). These are not bootstrapped OIS zero rates. Dividend yield is four times the latest declared USD 0.27 quarterly dividend divided by spot, or 0.31244%/year; future dividends are not known. Maturity uses ACT/365 from the assumed December 24 13:00 EST early close to 16:00 EST on expiration. Neither quote age nor spot/option synchronization is available.

Run from the Git root with Python and requirements.txt installed:

```powershell
py -m experiments.apple_option_cross_section
py -m experiments.apple_option_report
py -m unittest discover -s tests -v
```

The first command requires the exact locally archived raw snapshots; it checks hashes and does not silently fetch replacement quotes. The report and notebooks use public aggregate outputs and embedded derived figures, so they remain readable without the raw data. Fresh market collection requires new snapshot provenance and a date-specific input amendment. Notebook code cells were executed locally in order; hosted Colab has not been tested.

The [application](Market_Application.ipynb) and [conclusion](Conclusion.ipynb) focus on this actual option-price question. The earlier historical-volatility forecasts and synthetic teaching material are preserved separately in [Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing](<Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/>). They do not serve as evidence for this market cross-section. Original accepted Phase 04 research is unchanged. Historical IV forecasting, a synchronized market test and a prospective price forecast remain separate unfinished questions.
