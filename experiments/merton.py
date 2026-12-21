"""Frozen Phase 06A synthetic physical-measure Merton experiment."""
import csv
from math import exp, expm1, log, pi, sqrt
from pathlib import Path
from statistics import NormalDist

import matplotlib.pyplot as plt
import numpy as np

CHAPTER = Path("06_Merton_Jump_Diffusion")
NORMAL = NormalDist()
S0, MU, SIGMA, LAMBDA, J, D = 100., .10, .45, 3., -.15, .25
GBM_VOL = sqrt(SIGMA**2 + LAMBDA*(J**2+D**2))
HORIZONS = (1,5,21,63,252)
N = 100000


def drift(vol,intensity):
    return MU-intensity*expm1(J+D**2/2)-vol**2/2


def mixture(t,vol,intensity):
    """(Poisson mass, conditional log-return mean, conditional SD)."""
    rate=intensity*t
    prob=exp(-rate)
    mass=0.
    components=[]
    n=0
    while True:
        components.append((prob,drift(vol,intensity)*t+n*J,sqrt(vol**2*t+n*D**2)))
        mass+=prob
        if 1-mass<1e-14:
            return components
        n+=1
        prob*=rate/n


def cdf(x,components):
    return sum(w*NORMAL.cdf((x-m)/s) for w,m,s in components)


def risk(components,confidence):
    tail=1-confidence
    low=min(m-12*s for _,m,s in components)
    high=max(m+12*s for _,m,s in components)
    for _ in range(80):
        mid=(low+high)/2
        if cdf(mid,components)<tail:
            low=mid
        else:
            high=mid
    q=(low+high)/2
    partial=sum(w*exp(m+s*s/2)*NORMAL.cdf((q-m-s*s)/s) for w,m,s in components)
    return 1-exp(q),1-partial/tail


def moments(t):
    def price_moment(k):
        return S0**k*exp(t*(k*drift(SIGMA,LAMBDA)+k*k*SIGMA**2/2+
                              LAMBDA*expm1(k*J+k*k*D*D/2)))
    a,b,c,d=[price_moment(k) for k in (1,2,3,4)]
    var=b-a*a
    fourth=d-4*a*c+6*a*a*b-3*a**4
    lv=t*GBM_VOL**2
    fourth_log=3*lv**2+t*LAMBDA*(J**4+6*J**2*D**2+3*D**4)
    def var_se(v,f):
        return sqrt((f-(N-3)/(N-1)*v*v)/N)
    p0=exp(-LAMBDA*t)
    return dict(price_mean=(a,sqrt(var/N)),price_variance=(var,var_se(var,fourth)),
                log_mean=(t*(drift(SIGMA,LAMBDA)+LAMBDA*J),sqrt(lv/N)),
                log_variance=(lv,var_se(lv,fourth_log)),count_mean=(LAMBDA*t,sqrt(LAMBDA*t/N)),
                zero_share=(p0,sqrt(p0*(1-p0)/N)))


def increment(z,n,jump_z,vol,intensity):
    return drift(vol,intensity)/252+vol/sqrt(252)*z+n*J+D*np.sqrt(n)*jump_z


def simulate():
    rng=np.random.default_rng(42)
    lr=np.zeros(N)
    gbm=np.zeros(N)
    counts=np.zeros(N,dtype=int)
    trace=[(S0,S0,0)]
    samples={}
    for h in range(1,253):
        z=rng.standard_normal(N)
        n=rng.poisson(LAMBDA/252,N)
        jz=rng.standard_normal(N)
        lr+=increment(z,n,jz,SIGMA,LAMBDA)
        gbm+=drift(GBM_VOL,0)/252+GBM_VOL/sqrt(252)*z
        counts+=n
        trace.append((S0*exp(lr[0]),S0*exp(gbm[0]),n[0]))
        if h in HORIZONS:
            samples[h]=(lr.copy(),gbm.copy(),counts.copy())
    return np.array(trace),samples


def empirical(loss,confidence):
    ordered=np.sort(loss)
    # Both frozen tail fractions contain an integer number of paths in each batch.
    k=round(len(loss)*(1-confidence))
    return np.array([np.quantile(ordered,confidence),ordered[-k:].mean()])


def main():
    trace,samples=simulate()
    records=[]
    def record(h,model,metric,theory,estimate,se):
        records.append(dict(steps=h,model=model,metric=metric,theory=theory,estimate=estimate,
                            standard_error=se,z=(estimate-theory)/se))
    for h,(lr,gbm,counts) in samples.items():
        t=h/252
        price=S0*np.exp(lr)
        assert np.all(np.isfinite(price)&(price>0))
        estimates=(price.mean(),price.var(ddof=1),lr.mean(),lr.var(ddof=1),counts.mean(),np.mean(counts==0))
        for (metric,(value,se)),estimate in zip(moments(t).items(),estimates):
            record(h,"Merton",metric,value,estimate,se)
        for label,logret,vol,lam in (("Merton",lr,SIGMA,LAMBDA),("GBM",gbm,GBM_VOL,0)):
            parts=mixture(t,vol,lam)
            for confidence in (.95,.99):
                target=risk(parts,confidence)
                assert target[1]>=target[0] and abs(cdf(log(1-target[0]),parts)-(1-confidence))<1e-12
                loss=-np.expm1(logret)
                est=empirical(loss,confidence)
                se=np.std([empirical(batch,confidence) for batch in np.split(loss,20)],axis=0,ddof=1)/sqrt(20)
                for i,metric in enumerate(("VaR","ES")):
                    record(h,label,metric+str(round(100*confidence)),target[i],est[i],se[i])
    with (CHAPTER/"synthetic_checks.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    dest=CHAPTER/"figures"
    dest.mkdir(exist_ok=True)
    fig,ax=plt.subplots(layout="constrained")
    ax.plot(trace[:,0],label="Merton")
    ax.plot(trace[:,1],label="Variance-matched GBM")
    jumps=np.flatnonzero(trace[:,2])
    ax.scatter(jumps,trace[jumps,0],marker="x",color="black",label="Jump session")
    ax.set(xlabel="Sessions",ylabel="Price units, initial value 100")
    ax.legend()
    fig.savefig(dest/"paired_path.png",dpi=140)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    for h,ax in zip((21,252),axes):
        for label,values,vol,lam in (("Merton",samples[h][0],SIGMA,LAMBDA),("GBM",samples[h][1],GBM_VOL,0)):
            x=np.linspace(values.min(),values.max(),450)
            ax.hist(values,bins=80,density=True,histtype="step",alpha=.5)
            density=sum(w*np.exp(-.5*((x-m)/s)**2)/(s*sqrt(2*pi)) for w,m,s in mixture(h/252,vol,lam))
            ax.plot(x,density,label=label)
        ax.set(title=f"{h} sessions",xlabel="Log return",ylabel="Density")
        ax.legend()
    fig.savefig(dest/"return_mixture.png",dpi=140)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    for confidence,ax in zip((95,99),axes):
        for model in ("Merton","GBM"):
            for metric in ("VaR","ES"):
                values=[r["theory"]*100 for r in records if r["model"]==model and r["metric"]==metric+str(confidence)]
                ax.plot(HORIZONS,values,marker="o",label=model+" "+metric)
        ax.set(title=f"{confidence}% risk",xlabel="Sessions",ylabel="Loss (% initial wealth)")
        ax.legend()
    fig.savefig(dest/"tail_risk.png",dpi=140)
    plt.close(fig)
    worst=max(records,key=lambda r:abs(r["z"]))
    print("Largest standardized discrepancy",worst)
    if abs(worst["z"])>5:
        raise ValueError("Frozen statistical tolerance exceeded; retain results for review")


if __name__=="__main__":
    main()
