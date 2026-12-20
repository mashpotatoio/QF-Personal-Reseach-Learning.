"""Replicate the frozen quarterly pilot. All monetary results are USDT per BTC."""
from datetime import datetime, timezone
from statistics import mean
from math import exp
import json
from urllib.request import urlopen

import matplotlib.pyplot as plt
from pathlib import Path
from experiments.btc_dated_futures import ROOT, closes, fair_forward

CASES = (("250627", ("04", "05", "06")), ("250926", ("07", "08", "09")))
URL = "https://fapi.binance.com/futures/data/delivery-price?pair=BTCUSDT"


def fee_cost(s, f, exit_spot, settlement, days):
    """Illustrative undiscounted tier: 10 bp spot, 5 bp futures and delivery."""
    return (0.001*s + 0.0005*f)*exp(0.05*days/365) + 0.001*exit_spot + 0.0005*settlement


def main():
    ROOT.mkdir(exist_ok=True)
    cache = ROOT / "delivery-prices-2025.json"
    if not cache.exists():
        with urlopen(URL, timeout=30) as response:
            cache.write_text(json.dumps(json.load(response)))
    records = json.loads(cache.read_text())
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), layout="constrained")
    for ax, (code, months) in zip(axes, CASES):
        date = datetime.strptime(code, "%y%m%d").replace(hour=8, tzinfo=timezone.utc)
        expiry = date.timestamp()
        settlement, = [float(r["deliveryPrice"]) for r in records if datetime.fromtimestamp(
            r["deliveryTime"]/1000, timezone.utc).date() == date.date()]
        spot = closes("spot", "BTCUSDT", 1000000, months, expiry+1)
        future = closes("futures/um", "BTCUSDT_"+code, 1000, months, expiry)
        exit_spot = spot[expiry][0]
        residual = exit_spot - settlement
        dates, rows = [], []
        for t in sorted(spot.keys() & future.keys()):
            s, sv = spot[t]
            f, fv = future[t]
            if min(sv, fv) <= 0:
                continue
            days = (expiry-t)/86400
            gross = f - fair_forward(s, .05, days)
            adjusted = gross + residual
            net = adjusted - fee_cost(s, f, exit_spot, settlement, days)
            rows.append((days, gross, adjusted, net, s, f))
            dates.append(datetime.fromtimestamp(t, timezone.utc))
        print(code, len(rows), "settlement,exit,residual", settlement, exit_spot, round(residual,2))
        for i in (1, 2, 3):
            values = [r[i] for r in rows]
            print("gross adjusted net".split()[i-1], round(mean(values),2), round(100*mean(v>0 for v in values),2))
            ax.plot(dates, values, lw=.65, label=["Gross","Settlement-adjusted","After illustrative fees"][i-1])
        effective = datetime(2025,8,12,7,tzinfo=timezone.utc)
        for discount in (.10,.14,.18):
            benefit = [discount*.0005*r[5]*exp(.05*r[0]/365) if t >= effective else 0
                       for t,r in zip(dates, rows)]
            print("conditional entry discount", discount, "mean net",
                  round(mean(r[3]+b for r,b in zip(rows, benefit)),2))
        for rate in (0, .025, .05, .10, .20):
            print("rate", rate, "positive % at 0/10/25/50 bp", [
                round(100*mean(f > fair_forward(s,rate,d)+s*b/10000 for d,_,_,_,s,f in rows),2)
                for b in (0,10,25,50)])
        for low, high in ((0,1),(1,7),(7,14),(14,30),(30,60),(60,90)):
            bucket = [r[2] for r in rows if low <= r[0] < high]
            print("days", low, high, "n,mean adjusted", len(bucket), round(mean(bucket),2))
        ax.axhline(0, color="black", lw=.5)
        ax.set_title("BTCUSDT_"+code)
        ax.set_ylabel("USDT per BTC")
        ax.legend()
    fig.savefig(Path("01_Forward_Pricing_and_Arbitrage/figures/quarterly_comparison.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()

