# Settlement benchmark fixed before December evaluation

Use the first calendar month of each quarter through the last completed hourly interval before 08:00 UTC delivery. Price one BTC against the linear BTCUSDT quarterly. Require positive volume on both legs. Apply 5% continuous ACT/365 financing, 10 bp on each spot leg and 5 bp on futures entry and delivery. Finance both entry fees. Hold rates and costs fixed across expiries.

Primary terminal spot proxy is total traded USDT divided by total BTC during the 30 completed one-minute bars from 07:30 to 08:00 UTC. Final hourly close is the sensitivity. This choice followed June and September inspection. December 2025 is the first chronological evaluation under the revised specification. Signed residual equals spot liquidation proxy less official delivery. All entries in one expiry share that residual. Historical prices and proxy fills only; raw files stay local.
