"""Apple GBM under the historical measure. Risk is fractional loss of initial wealth."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from math import exp, sqrt
from pathlib import Path
from statistics import NormalDist
import matplotlib.pyplot as plt
import numpy as np

CHAPTER = Path("04_GBM_and_Risk_Analysis")
CACHE = Path("data/AAPL-2015-2025.json")
DIGEST = "79c254f2fba1d4e692da2ded09e19bc2ef96b1cfd491b4538f272771237a6ff0"
HORIZONS = (1,5,21,63,252)
NORMAL = NormalDist()


def analytic_risk(m,s,confidence):
    """m and s are mean and standard deviation of horizon log return."""
    if not 0<confidence<1 or s<0:
        raise ValueError("Invalid confidence or dispersion")
    tail=1-confidence
    z=NORMAL.inv_cdf(tail)
    return 1-exp(m+s*z),1-exp(m+s*s/2)*NORMAL.cdf(z-s)/tail


def empirical_risk(loss,confidence):
    """Integrate the empirical upper quantile, including fractional boundary mass."""
    ordered=np.sort(loss)[::-1]
    mass=len(ordered)*(1-confidence)
    n=int(mass)
    es=(ordered[:n].sum()+(mass-n)*ordered[n])/mass
    return float(np.quantile(loss,confidence)),float(es)


def source():
    raw=CACHE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("AAPL snapshot hash mismatch")
    r=json.loads(raw)["chart"]["result"][0]
    if r["meta"]["symbol"]!="AAPL" or r["meta"]["currency"]!="USD":
        raise ValueError("Unexpected instrument")
    dates=np.array([datetime.fromtimestamp(t,timezone.utc).date() for t in r["timestamp"]],dtype="datetime64[D]")
    prices=np.array(r["indicators"]["adjclose"][0]["adjclose"],dtype=float)
    if len(dates)!=len(prices) or np.any(np.diff(dates).astype(int)<=0) or not np.all(np.isfinite(prices)&(prices>0)):
        raise ValueError("Invalid price history")
    return dates,prices


def monte_carlo(a,s):
    rng=np.random.default_rng(42)
    logwealth=np.zeros(100000)
    euler=np.ones(100000)
    mu=a+s*s/2
    samples={}
    ever_nonpositive=np.zeros(len(euler),dtype=bool)
    paths=[np.ones(20)]
    for day in range(1,253):
        shock=s*rng.standard_normal(len(euler))
        logwealth+=a+shock
        euler*=1+mu+shock
        ever_nonpositive |= euler <= 0
        wealth=np.exp(logwealth)
        paths.append(wealth[:20].copy())
        if day in HORIZONS:
            samples[day]=(wealth,euler.copy(),int(ever_nonpositive.sum()))
    return samples,np.array(paths)


def write(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    dates,p=source()
    train=p[dates<np.datetime64("2024-01-01")]
    ret=np.diff(np.log(train))
    a,s=ret.mean(),ret.std(ddof=1)
    mu=252*(a+s*s/2)
    start=len(train)-1
    samples,paths=monte_carlo(a,s)
    summary,ledger,checks=[],[],[]
    for h in HORIZONS:
        wealth,euler,nonpositive=samples[h]
        m,v=h*a,h*s*s
        mean=np.exp(m+v/2)
        var=mean**2*np.expm1(v)
        se=np.sqrt(var/len(wealth))
        if abs(wealth.mean()-mean)>5*se:
            raise ValueError("Monte Carlo mean outside five standard errors")
        checks.append(dict(h=h,analytic_mean=mean,mc_mean=wealth.mean(),mc_se=se,
            nonpositive_euler_paths=nonpositive, variance_se=np.std((wealth-mean)**2,ddof=1)/sqrt(len(wealth)),analytic_variance=var,mc_variance=wealth.var(ddof=1),mc_median=np.median(wealth),
            analytic_median=exp(m),exact_euler_rmse=np.sqrt(np.mean((wealth-euler)**2))))
        origin=p[start:-h]
        actual=p[start+h:]
        if dates[start]!=np.datetime64("2023-12-29") or np.any(dates[start+h:]<np.datetime64("2024-01-01")) or np.any(dates[start+h:]>=np.datetime64("2026-01-01")):
            raise ValueError("Invalid evaluation dates")
        loss=1-actual/origin
        hist=1-train[h:]/train[:-h]
        for i,(o,y) in enumerate(zip(origin,actual)):
            ledger.append(dict(h=h,origin=str(dates[start+i]),target=str(dates[start+i+h]),
                               initial=o,actual=y,mean=o*mean,loss=loss[i]))
        for conf in (.95,.99):
            for method,(q,es) in (("GBM",analytic_risk(m,s*sqrt(h),conf)),
                   ("Monte Carlo",empirical_risk(1-wealth,conf)),("Historical",empirical_risk(hist,conf))):
                # Independent path batches estimate sampling error of MC quantile and ES.
                batch_se=["",""]
                if method=="Monte Carlo":
                    estimates=[empirical_risk(part,conf) for part in np.array_split(1-wealth,20)]
                    batch_se=np.std(estimates,axis=0,ddof=1)/sqrt(20)
                hit=loss>q
                summary.append(dict(h=h,confidence=conf,method=method,n=len(loss),var=q,es=es,mc_var_se=batch_se[0],mc_es_se=batch_se[1],
                    breaches=int(hit.sum()),breach_rate=hit.mean(),tail_mean=loss[hit].mean() if hit.any() else "",
                    interval90_coverage=np.mean((actual/origin>=np.exp(m-1.644853627*s*sqrt(h)))&
                        (actual/origin<=np.exp(m+1.644853627*s*sqrt(h)))) if method=="GBM" else "",
                    gbm_rmse=np.sqrt(np.mean((actual-origin*mean)**2)) if method=="GBM" else "",
                    persistence_rmse=np.sqrt(np.mean((actual-origin)**2)) if method=="GBM" else ""))
    write(CHAPTER/"risk_evaluation.csv",summary)
    write(CHAPTER/"simulation_checks.csv",checks)
    write(Path("data/apple_forecasts.csv"),ledger)
    z=(ret-a)/s
    stats=dict(first=str(dates[0]),calibration_end=str(dates[start]),last=str(dates[-1]),n_returns=len(ret),
               mean_log_return=a,daily_variance=s*s,annual_drift=mu,annual_vol=s*np.sqrt(252),
               excess_kurtosis=np.mean(z**4)/(np.mean(z**2)**2)-3,skewness=np.mean(z**3)/(np.mean(z**2)**1.5),
               min_return=ret.min(),max_return=ret.max(),median_return=np.median(ret),
               calibration_max_drawdown=np.min(train/np.maximum.accumulate(train)-1))
    (CHAPTER/"calibration.json").write_text(json.dumps(stats,indent=2))
    dest=CHAPTER/"figures"
    dest.mkdir(exist_ok=True)
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout="constrained")
    axes[0,0].plot(dates[:len(train)],train)
    axes[0,0].set_ylabel("Adjusted AAPL price (USD)")
    axes[0,1].plot(dates[1:len(train)],ret,lw=.5)
    axes[0,1].set_ylabel("Daily log return")
    axes[1,0].hist(z,bins=75,density=True)
    x=np.linspace(-5,5,151)
    axes[1,0].plot(x,np.exp(-x*x/2)/np.sqrt(2*np.pi))
    axes[1,0].set_xlabel("Standardized return")
    axes[1,1].plot([NORMAL.inv_cdf((i+.5)/len(z)) for i in range(len(z))],np.sort(z))
    axes[1,1].plot(x,x,"--")
    axes[1,1].set_xlabel("Normal quantile")
    axes[1,1].set_ylabel("Sample quantile")
    fig.savefig(dest/"calibration.png",dpi=130)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    axes[0].plot(paths,lw=.7)
    axes[0].set_xlabel("Sessions")
    axes[0].set_ylabel("Wealth per initial dollar")
    annual_loss=1-samples[252][0]
    axes[1].hist(annual_loss,bins=90,density=True)
    for label,v in zip(("99% VaR","99% ES"),analytic_risk(a*252,s*sqrt(252),.99)):
        axes[1].axvline(v,label=label,ls="--" if "ES" in label else "-")
    axes[1].set_xlabel("One-year loss per initial dollar")
    axes[1].legend()
    fig.savefig(dest/"simulation_risk.png",dpi=130)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    for ax,conf in zip(axes,(.95,.99)):
        for method in ("GBM","Historical"):
            ax.plot(HORIZONS,[100*r["breach_rate"] for r in summary if r["confidence"]==conf and r["method"]==method],marker="o",label=method)
        ax.axhline(100*(1-conf),ls=":",color="black")
        ax.set_title(f"{conf:.0%} VaR")
        ax.set_xlabel("Sessions")
        ax.set_ylabel("Holdout breaches (%)")
        ax.legend()
    fig.savefig(dest/"holdout_breaches.png",dpi=130)
    plt.close(fig)
    print(stats)
    print([r for r in summary if r["method"]=="GBM" and r["confidence"]==.99 and r["h"] in (1,252)])


if __name__=="__main__":
    main()

