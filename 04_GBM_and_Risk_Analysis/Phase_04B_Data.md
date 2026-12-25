# Data availability and provenance

Reviewed 2026-12-25. Existing historical input: Yahoo Finance chart API, AAPL, USD, daily regular-session adjusted closes, 2015-01-02–2025-12-31, retrieved 2026-12-20. SHA-256: `79c254f2fba1d4e692da2ded09e19bc2ef96b1cfd491b4538f272771237a6ff0`. See [original provenance](README.md). The loader rejects nonpositive/missing prices and unordered dates rather than interpolating. This later adjusted snapshot is not a point-in-time vintage; dividends and splits are embedded in adjusted levels. Trading dates use UTC dates derived from provider timestamps; this is not synchronized intraday quote data. Raw response and row-level forecasts remain ignored under data/. Redistribution rights are unconfirmed.

## Options source investigation

- [Cboe DataShop option quote intervals](https://datashop.cboe.com/option-quote-intervals) describes historical interval quotes. Access requires an appropriate order/license; no purchase was made. Confirm underlying quote synchronization, dividends, rate coverage and research/derived-output rights before choosing a product.
- [Alpha Vantage documentation](https://www.alphavantage.co/documentation/#historical-options) describes historical option chains by date as a premium API. No key, subscription or authorized data is available here. Daily historical chains are not necessarily synchronized to the underlying or suitable for a 60-second quote filter.
- [Tradier market data](https://docs.tradier.com/brokerage-api/market-data/get-option-chains) requires account credentials. Its documented research-use restrictions make it unsuitable without separate permission for this project; current chain access does not establish expired-chain access.
- [Cboe delayed quotes dashboard](https://www.cboe.com/data/quotes/OPTIONS_QUOTES/dashboard/) prohibits automated extraction. It was not scraped. Browser-visible prices are not an authorized reproducible chain archive.

No local authorized current or historical option-chain file, synchronized spot, rate curve or dividend forecast was found. Therefore no market-IV observations, market option metrics CSV, historical IV backtest or timestamped market forecast has been produced. Source availability is not proof of data rights. No unrelated index is substituted.

## Required local ingestion contract

Keep the source response, normalized CSV, rejection ledger and manifest under `data/phase04b/`. Manifest: provider/request, retrieval UTC, observation convention/timezone, sample coverage, currency, exercise/deliverable conventions, rate compounding and curve dates, dividend source/as-of date, corporate-action adjustments, missing-field policy, SHA-256 for each file, source license and derived-output permission. Do not publish account identifiers or credentials.

Rows require observation timestamp with offset, option quote timestamp, underlying quote timestamp, spot, strike, expiry timestamp with offset, call/put, American/European style, standard deliverable indicator, bid, ask, last trade and its timestamp, volume, open interest, continuously compounded maturity-matched rate and dividend assumptions available at origin. Missing volume/last trade may be explicitly marked missing; they are not replacements for bid/ask or timestamps. Preserve original exchange timezone (normally America/New_York); convert to UTC for age and maturity calculations. Record zero-volume and stale-last sensitivity separately.

Historical price-target data for IV evaluation must be split-consistent ex-dividend prices, with a documented mapping across splits. Prospective target dates require the exchange calendar, not guessed future sessions. Archive forecast inputs and output with an immutable hash, actual timestamp, horizon brackets, forecast variance, target definition and model version. Evaluate only after the target observation arrives.
