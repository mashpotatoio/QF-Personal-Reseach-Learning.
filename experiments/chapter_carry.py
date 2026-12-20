"""Rebuild comparative figures and aggregate scenario statistics from local archives."""
import csv
import json
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from experiments.quarterly_comparison import CASES, ROOT, closes, fee_cost
from experiments.settlement_window import window_prices

CHAPTER = Path("01_Forward_Pricing_and_Arbitrage")
CONTRACTS = (*CASES, ("251226", ("10", "11", "12")))


def observations(code, months):
    date = datetime.strptime(code, "%y%m%d").replace(hour=8, tzinfo=timezone.utc)
    expiry = date.timestamp()
    records = json.loads((ROOT / "delivery-prices-2025.json").read_text())
    settlement, = [float(r["deliveryPrice"]) for r in records if
                   datetime.fromtimestamp(r["deliveryTime"]/1000, timezone.utc).date() == date.date()]
    spot = closes("spot", "BTCUSDT", 1000000, months, expiry)
    future = closes("futures/um", "BTCUSDT_"+code, 1000, months, expiry)
    times = sorted(t for t in spot.keys() & future.keys() if min(spot[t][1],future[t][1]) > 0)
    s = np.array([spot[t][0] for t in times])
    f = np.array([future[t][0] for t in times])
    days = (expiry-np.array(times))/86400
    vwap, last = window_prices(code)
    fees = np.array([fee_cost(a,b,vwap,settlement,d) for a,b,d in zip(s,f,days)])
    return times, s, f, days, vwap, last, settlement, fees


def main():
    rates = [0,.025,.05,.10,.20]
    costs = [0,10,25,50]
    fig, axes = plt.subplots(3,3,figsize=(14,11),layout="constrained")
    with (CHAPTER/"scenario_statistics.csv").open("w",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("contract rate cost_bp n mean median sd min max p05 p95 positive_pct episodes median_hours max_hours".split())
        for column,(code,months) in enumerate(CONTRACTS):
            times,s,f,days,vwap,last,settlement,fees = observations(code,months)
            fair = s*np.exp(.05*days/365)
            net = f-fair+vwap-settlement-fees
            print(code,len(net),"VWAP,settlement,close,mean net,% positive",*[round(float(x),2) for x in
                  (vwap,settlement,last,net.mean(),100*np.mean(net>0))])
            print("mean net by remaining days 0/1/7/14/30/60/90",
                  [round(net[(days>=a)&(days<b)].mean(),2) for a,b in zip([0,1,7,14,30,60],[1,7,14,30,60,90])])
            heat = []
            for rate in rates:
                rate_row = []
                for bp in costs:
                    values = f-s*np.exp(rate*days/365)-s*bp/10000
                    positive_times = np.array(times)[values>0]
                    runs = [len(list(g)) for _,g in groupby(enumerate(positive_times),lambda pair:pair[1]-3600*pair[0])]
                    share = 100*np.mean(values>0)
                    rate_row.append(share)
                    writer.writerow([code,rate,bp,len(values),*np.round([values.mean(),np.median(values),
                        values.std(ddof=1),values.min(),values.max(),*np.percentile(values,[5,95]),share],4),
                        len(runs),np.median(runs) if runs else 0,max(runs,default=0)])
                heat.append(rate_row)
            ax = axes[0,column]
            for series,label in ((s,"Spot"),(f,"Futures"),(fair,"Fair forward")):
                ax.plot(days,series,label=label,lw=.7)
            ax.set_title("BTCUSDT_"+code)
            ax.set_ylabel("USDT/BTC")
            ax.invert_xaxis()
            ax.set_xlabel("Days remaining")
            ax.legend()
            axes[1,column].hist(net,bins=35)
            axes[1,column].axvline(0,color="black")
            axes[1,column].set_xlabel("VWAP net, USDT/BTC")
            axes[1,column].set_ylabel("Hourly observations")
            ax=axes[2,column]
            img=ax.imshow(heat,vmin=0,vmax=100,aspect="auto")
            ax.set_xticks(range(4),costs)
            ax.set_yticks(range(5),[100*r for r in rates])
            ax.set_xlabel("Aggregate cost, bp of spot")
            ax.set_ylabel("Funding, % per year")
        fig.colorbar(img,ax=list(axes[2]),label="Positive financed spread, % before settlement")
    fig.savefig(CHAPTER/"figures/contract_diagnostics.png",dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
