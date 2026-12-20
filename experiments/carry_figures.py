"""Phase 01 teaching charts. Regenerate after the archive and settlement report."""
import matplotlib.pyplot as plt
import numpy as np
from experiments.chapter_carry import CHAPTER, CONTRACTS, observations


def export(name,x,y):
    plt.xlabel(x)
    plt.ylabel(y)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(CHAPTER/"figures"/(name+".png"),dpi=130)
    plt.close()


def main():
    days=np.linspace(0,365)
    for rate in (0,.025,.05,.1):
        plt.plot(days,62000-60000*np.exp(rate*days/365),label=f"{rate:.1%} funding")
    plt.axhline(0,color="black",lw=.6)
    export("synthetic_break_even","Days remaining","Delivery less financed spot, USD/BTC")
    datasets=[(code,observations(code,months)) for code,months in CONTRACTS]
    for metric,name,y in ((0,"historical_basis","Futures minus spot, USDT/BTC"),
                          (1,"implied_carry","Annualized implied carry, %"),
                          (2,"maturity_analysis","Mean VWAP net, USDT/BTC"),
                          (3,"settlement_residual","Spot less official delivery, USDT/BTC"),
                          (4,"positive_frequency","Positive hourly financed spreads, %")):
        for index,(code,(_,s,f,d,v,last,delivery,fees)) in enumerate(datasets):
            gross=f-s*np.exp(.05*d/365)
            if metric==0:
                plt.plot(d,gross+s*np.expm1(.05*d/365),lw=.6,label=code)
            elif metric==1:
                mask=d>=1
                plt.plot(d[mask],100*365*np.log(f[mask]/s[mask])/d[mask],lw=.6,label=code)
            elif metric==2:
                edges=[0,1,7,14,30,60,90]
                net=gross+v-delivery-fees
                plt.plot(range(6),[net[(d>=a)&(d<b)].mean() for a,b in zip(edges,edges[1:])],"o-",label=code)
                plt.xticks(range(6),["0–1","1–7","7–14","14–30","30–60","60–90"])
            elif metric==3:
                plt.bar(np.arange(2)+index*.23,[last-delivery,v-delivery],width=.22,label=code)
                plt.xticks([.23,1.23],["Final close","Window VWAP"])
            else:
                costs=[0,10,25,50]
                plt.bar(np.arange(4)+index*.23,[100*np.mean(gross>s*b/10000) for b in costs],width=.22,label=code)
                plt.xticks(np.arange(4)+.23,costs)
        plt.axhline(0,color="black",lw=.6)
        export(name,["Days remaining","Days remaining (at least one)","Days remaining","Exit benchmark","Aggregate costs, bp"][metric],y)


if __name__=="__main__":
    main()
