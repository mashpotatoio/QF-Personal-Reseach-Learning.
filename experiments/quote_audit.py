"""First-of-month quote audit on an hourly UTC grid using recorder arrival time."""
import csv
import gzip
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from urllib.request import urlopen
from shutil import copyfileobj

from experiments.btc_dated_futures import closes
from experiments.quarterly_comparison import CASES, ROOT, fee_cost, fair_forward


def quote_grid(month, exchange, symbol, max_age_us=5_000_000):
    url = f"https://datasets.tardis.dev/v1/{exchange}/quotes/2025/{month}/01/{symbol}.csv.gz"
    file = ROOT / f"{exchange}-{symbol}-{month}.csv.gz"
    if not file.exists():
        tmp = file.with_suffix(".partial")
        with urlopen(url, timeout=90) as source, tmp.open("wb") as output:
            copyfileobj(source, output)
        tmp.replace(file)
    start = int(datetime(2025, int(month), 1, tzinfo=timezone.utc).timestamp()*1e6)
    grid = iter(start + h*3600_000000 for h in range(1,24))
    target = next(grid)
    samples = {}
    last = None
    with gzip.open(file, "rt") as source:
        for row in csv.DictReader(source):
            now = int(row["local_timestamp"])
            while now > target:
                if last and (max_age_us is None or target - int(last["local_timestamp"]) <= max_age_us):
                    samples[target] = last
                target = next(grid, None)
                if target is None:
                    return samples
            last = row
    return samples


def main():
    # Settlement and terminal close from the independently reproducible hourly report.
    exits = {"250627": (106869.71, 107046.10), "250926": (109320.02, 109049.70)}
    for code, months in CASES:
        expiry = datetime.strptime(code,"%y%m%d").replace(hour=8,tzinfo=timezone.utc).timestamp()
        exit_spot, settlement = exits[code]
        spot_closes = closes("spot", "BTCUSDT", 1000000, months, expiry)
        fut_closes = closes("futures/um", "BTCUSDT_"+code, 1000, months, expiry)
        samples = []
        for month in months:
            with ThreadPoolExecutor(2) as pool:
                a = pool.submit(quote_grid, month, "binance", "BTCUSDT")
                b = pool.submit(quote_grid, month, "binance-futures", "BTCUSDT_"+code)
                spot, future = a.result(), b.result()
            for t in sorted(spot.keys() & future.keys()):
                s, f = spot[t], future[t]
                if not all(r["bid_price"] and r["ask_price"] and 0 < float(r["bid_price"]) <= float(r["ask_price"]) for r in (s,f)):
                    continue
                size = min(float(s["ask_amount"] or 0), float(f["bid_amount"] or 0))
                if size <= 0:
                    continue
                ask, bid = float(s["ask_price"]), float(f["bid_price"])
                days = (expiry - t/1e6)/86400
                gross = bid - fair_forward(ask,.05,days)
                net = gross + exit_spot - settlement - fee_cost(ask,bid,exit_spot,settlement,days)
                s_close = spot_closes[t//1000000][0]
                f_close = fut_closes[t//1000000][0]
                close_net = f_close - fair_forward(s_close,.05,days) + exit_spot - settlement - fee_cost(s_close,f_close,exit_spot,settlement,days)
                samples.append((size, gross, net, close_net))
        for minimum in (0, .01, 1):
            eligible = [(g,n,c) for size,g,n,c in samples if size >= minimum]
            print(code, "of 69 candidate hours, minimum BTC", minimum, "count", len(eligible))
            if eligible:
                print("gross/net/paired close net per BTC and positive quote net %",
                      [round(mean(c),2) for c in zip(*eligible)],
                      round(100*mean(n>0 for _,n,_ in eligible),2))

if __name__ == "__main__":
    main()




