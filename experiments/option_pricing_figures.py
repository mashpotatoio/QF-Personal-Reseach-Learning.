"""Regenerate Phase 02 teaching figures using deterministic controls."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from experiments.binomial import tree, crr_price, payoff, black_scholes

DEST = Path("02_Option_Pricing")
STEPS = (1,2,5,10,25,50,100,200,500,1000)


def save(name,x,y):
    plt.xlabel(x)
    plt.ylabel(y)
    plt.tight_layout()
    plt.savefig(DEST/"figures"/(name+".png"),dpi=130)
    plt.close()


def main():
    (DEST/"figures").mkdir(exist_ok=True)
    s=np.linspace(60,145,200)
    call,put=[tree(100,100,1.2,.9,1.05,1,k)[1][0][0] for k in ("call","put")]
    fig,axes=plt.subplots(1,2,figsize=(9,4),sharey=True)
    for ax,k,p in zip(axes,("call","put"),(call,put)):
        for sign,position in ((1,"Long"),(-1,"Short")):
            ax.plot(s,sign*payoff(s,100,k),ls="--",label=position+" payoff")
            ax.plot(s,sign*(payoff(s,100,k)-1.05*p),label=position+" profit")
        ax.set_title(k.title())
        ax.set_xlabel("Terminal stock price")
        ax.legend(fontsize=8)
    save("option_payoff_profit","Terminal stock price","Cash at expiry, premium carried at 5%")
    for n,name in ((1,"one_period_tree"),(2,"two_period_tree"),(2,"dynamic_replication")):
        stock,val,delta,cash=tree(100,100,1.2,.9,1.05,n,"call")
        fig,ax=plt.subplots(figsize=(8,4))
        for i in range(n+1):
            for j in range(i+1):
                y=2*j-i
                if i<n:
                    ax.plot([i,i+1],[y,y-1],color="0.75")
                    ax.plot([i,i+1],[y,y+1],color="0.75")
                label=f"S {stock[i][j]:g}\nC {val[i][j]:.2f}"
                if name=="dynamic_replication" and i<n:
                    label=f"Δ {delta[i][j]:.3f}\nCash {cash[i][j]:.2f}"
                ax.text(i,y,label,ha="center",va="center",bbox=dict(facecolor="white",edgecolor="none"))
        ax.set_xlim(-.3,n+.3)
        ax.set_ylim(-n-.5,n+.5)
        ax.set_xticks(range(n+1))
        ax.set_yticks([])
        save(name,"Period","Stock and option states")
    x=np.array([90,120])
    for y,label in ((2*x/3,"Stock leg"),([-60,-60],"Debt at expiry"),(2*x/3-60,"Portfolio"),(payoff(x,100,"call"),"Call payoff")):
        plt.scatter(x,y,label=label,marker="x" if label=="Call payoff" else "o",s=70)
    plt.legend()
    save("replicating_portfolio","Two modeled terminal prices","Terminal value")
    p=np.linspace(0,1,101)
    plt.plot(p,20*p,label="Physical expected payoff")
    plt.plot(p,20*p/1.05,label="Discounted physical expectation")
    plt.axhline(call,label="Replicating cost",color="black")
    plt.axvline(.5,label="Risk-neutral probability",ls=":",color="gray")
    plt.legend()
    save("physical_vs_risk_neutral","Physical up probability","Currency per share")
    plt.plot(s,payoff(s,100,"call")+100,label="Call + bond")
    plt.plot(s,payoff(s,100,"put")+s,"--",label="Put + stock")
    plt.legend()
    save("put_call_parity","Terminal stock price","Terminal portfolio value")
    fig1,ax1=plt.subplots()
    fig2,ax2=plt.subplots()
    with (DEST/"convergence.csv").open("w",newline="") as stream:
        w=csv.writer(stream)
        w.writerow(["kind","steps","CRR","analytic","absolute_error"])
        for k in ("call","put"):
            ref=black_scholes(100,100,.05,0,.2,1,k)
            prices=np.array([crr_price(100,100,.05,0,.2,1,n,k) for n in STEPS])
            errors=np.abs(prices-ref)
            w.writerows((k,n,v,ref,e) for n,v,e in zip(STEPS,prices,errors))
            ax1.semilogx(STEPS,prices,".-",label=k)
            ax1.axhline(ref,ls=":",color="gray")
            ax2.loglog(STEPS,errors,".-",label=k)
    for fig,ax,name,y in ((fig1,ax1,"binomial_convergence","European premium"),(fig2,ax2,"pricing_error","Absolute pricing error")):
        plt.figure(fig.number)
        ax.legend()
        save(name,"Tree steps",y)
    vols=np.linspace(.05,.6,35)
    for k in ("call","put"):
        plt.plot(vols,[crr_price(100,100,.05,0,v,1,200,k) for v in vols],label=k)
    plt.legend()
    save("volatility_sensitivity","Annual volatility","European premium")


if __name__=="__main__":
    main()
