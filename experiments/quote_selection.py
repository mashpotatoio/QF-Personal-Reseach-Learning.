"""Account for all 138 scheduled quote checks under the reviewed final-close comparison."""
import csv
from datetime import datetime, timezone
from statistics import mean
from experiments.chapter_carry import CHAPTER, observations
from experiments.quarterly_comparison import CASES, ROOT, fee_cost, fair_forward
from experiments.quote_audit import quote_grid


def main():
    report = ["# Sequential quote selection", "",
              "Final-close exit and illustrative fees held fixed. Each row uses matched candle entries except the final row. All means are USDT/BTC.", "",
              "| Contract | Stage | Hours | Mean net |", "|---|---|---:|---:|"]
    with (ROOT/"quote_rejections.csv").open("w",newline="") as stream:
        audit = csv.writer(stream)
        audit.writerow(["contract","utc","outcome","spot_age_s","future_age_s","depth_btc"])
        for code,months in CASES:
            times,s,f,days,_,last,settlement,_ = observations(code,months)
            def net(a,b,d):
                return b-fair_forward(a,.05,d)+last-settlement-fee_cost(a,b,last,settlement,d)
            bars = {t:(net(a,b,d),d) for t,a,b,d in zip(times,s,f,days)}
            stages = {"Full quarter":[x[0] for x in bars.values()], "Calendar":[],"Both records":[],
                      "Both fresh":[],"Valid positive size":[],"Depth at least 0.01 BTC":[],"Bid and ask":[]}
            for month in months:
                spot = quote_grid(month,"binance","BTCUSDT",None)
                future = quote_grid(month,"binance-futures","BTCUSDT_"+code,None)
                for hour in range(1,24):
                    dt = datetime(2025,int(month),1,hour,tzinfo=timezone.utc)
                    t = int(dt.timestamp()*1e6)
                    candle,d = bars[t//1000000]
                    stages["Calendar"].append(candle)
                    a,b = spot.get(t),future.get(t)
                    size = None
                    ages = [(t-int(r["local_timestamp"]))/1e6 if r else None for r in (a,b)]
                    reason = "missing quote"
                    if a and b:
                        stages["Both records"].append(candle)
                        reason = "stale " + ("spot" if ages[0]>5 else "future")
                        if max(ages)<=5:
                            stages["Both fresh"].append(candle)
                            reason="invalid book"
                            if all(0<float(r["bid_price"] or 0)<=float(r["ask_price"] or 0) for r in (a,b)):
                                size=min(float(a["ask_amount"] or 0),float(b["bid_amount"] or 0))
                                reason="zero size"
                                if size>0:
                                    stages["Valid positive size"].append(candle)
                                    reason="depth below 0.01 BTC"
                                    if size>=.01:
                                        stages["Depth at least 0.01 BTC"].append(candle)
                                        stages["Bid and ask"].append(net(float(a["ask_price"]),float(b["bid_price"]),d))
                                        reason="included"
                    audit.writerow([code,dt.isoformat(),reason,*ages,size])
            for label,values in stages.items():
                report.append(f"| {code} | {label} | {len(values)} | {mean(values):.2f} |")
    (CHAPTER/"Quote_selection.md").write_text("\n".join(report)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
