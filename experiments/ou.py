"""Exact OU transitions and synthetic conditional AR(1) estimation."""
import csv
from dataclasses import dataclass
from math import exp, expm1, isfinite, log, log1p, sqrt
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

DT = 1/252
CHAPTER = Path("05_Ornstein_Uhlenbeck")
HORIZONS = (1,5,21,63)


@dataclass(frozen=True)
class OU:
    speed: float
    level: float
    diffusion: float

    def __post_init__(self):
        if not all(map(isfinite,(self.speed,self.level,self.diffusion))) or self.speed<=0 or self.diffusion<0:
            raise ValueError("Expected finite OU parameters, positive speed and nonnegative diffusion")

    def transition(self,t):
        if not isfinite(t) or t<0:
            raise ValueError("Expected finite nonnegative time")
        phi=exp(-self.speed*t)
        alpha=-expm1(-self.speed*t)
        variance=self.diffusion**2*(-expm1(-2*self.speed*t))/(2*self.speed)
        return self.level*alpha,phi,variance

    def moments(self,x,t):
        _,_,variance=self.transition(t)
        return x+(self.level-x)*(-expm1(-self.speed*t)),variance

    @property
    def stationary_variance(self):
        return self.diffusion**2/(2*self.speed)

    @property
    def half_life(self):
        return log(2)/self.speed


def from_ar(intercept,phi,variance,dt=DT):
    if not 0<phi<1:
        raise ValueError("Slope incompatible with stationary OU: require 0 < phi < 1")
    if not all(map(isfinite,(intercept,variance,dt))) or dt<=0 or variance<0:
        raise ValueError("Invalid AR innovation variance, intercept or time step")
    speed=-(log1p(phi-1) if phi>.5 else log(phi))/dt
    return OU(speed,intercept/(1-phi),sqrt(variance*2*speed/(-expm1(-2*speed*dt))))


def trial_fits(model,rng):
    c,phi,q=model.transition(DT)
    n,steps=500,1260
    levels=np.empty((n,steps+1))
    levels[:,0]=rng.normal(model.level,sqrt(model.stationary_variance),n)
    for i in range(steps):
        levels[:,i+1]=c+phi*levels[:,i]+rng.normal(0,sqrt(q),n)
    x,y=levels[:,:-1],levels[:,1:]
    xm,ym=x.mean(axis=1),y.mean(axis=1)
    xc=x-xm[:,None]
    slopes=np.sum(xc*(y-ym[:,None]),axis=1)/np.sum(xc**2,axis=1)
    intercepts=ym-slopes*xm
    variances=np.mean((y-intercepts[:,None]-slopes[:,None]*x)**2,axis=1)
    rows=[]
    for i,(b,f,v) in enumerate(zip(intercepts,slopes,variances)):
        row=dict(speed_true=model.speed,trial=i+1,intercept=b,phi=f,innovation_var=v,
                 valid=0<f<1,speed="",level="",diffusion="",half_life="")
        if row["valid"]:
            fit=from_ar(b,f,v)
            row.update(speed=fit.speed,level=fit.level,diffusion=fit.diffusion,half_life=fit.half_life)
        rows.append(row)
    return rows


def save_csv(name,rows):
    with (CHAPTER/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    rng=np.random.default_rng(42)
    model=OU(4,50,30)
    n=100000
    c,phi,q=model.transition(DT)
    x=np.full(n,20.)
    checks=[]
    paths=[x[:10].copy()]
    for h in range(1,64):
        x=c+phi*x+rng.normal(0,sqrt(q),n)
        paths.append(x[:10].copy())
        if h in HORIZONS:
            expected,v=model.moments(20,h*DT)
            m_se=sqrt(v/n)
            v_se=v*sqrt(2/(n-1))
            measured=x.var(ddof=1)
            if abs(x.mean()-expected)>5*m_se or abs(measured-v)>5*v_se:
                raise ArithmeticError("Frozen conditional-moment check failed")
            checks.append(dict(h=h,mean=expected,mc_mean=x.mean(),mean_se=m_se,
                variance=v,mc_variance=measured,variance_se=v_se))
    initial=rng.normal(model.level,sqrt(model.stationary_variance),n)
    final=c+phi*initial+rng.normal(0,sqrt(q),n)
    corr=np.corrcoef(initial,final)[0,1]
    variance=final.var(ddof=1)
    if abs(variance-model.stationary_variance)>5*model.stationary_variance*sqrt(2/(n-1)):
        raise ArithmeticError("Stationary variance check failed")
    if abs(np.arctanh(corr)-np.arctanh(phi))>5/sqrt(n-3):
        raise ArithmeticError("Stationary lag correlation check failed")
    save_csv("conditional_moments.csv",checks)
    save_csv("stationarity.csv",[dict(variance=model.stationary_variance,mc_variance=variance,phi=phi,mc_correlation=corr)])
    summaries=[]
    all_rows=[]
    samples=[]
    for speed in (4,.25):
        truth=OU(speed,50,30)
        rows=trial_fits(truth,rng)
        all_rows.extend(rows)
        valid=[r for r in rows if r["valid"]]
        samples.append([r["level"] for r in valid])
        for key in ("speed","level","diffusion","half_life"):
            vals=np.array([r[key] for r in valid])
            summaries.append(dict(true_speed=speed,parameter=key,truth=getattr(truth,key),valid=len(valid),
                invalid=len(rows)-len(valid),bias=vals.mean()-getattr(truth,key),sd=vals.std(ddof=1),
                median=np.median(vals),p05=np.percentile(vals,5),p95=np.percentile(vals,95)))
    save_csv("synthetic_fits.csv",all_rows)
    save_csv("fit_summary.csv",summaries)
    dest=CHAPTER/"figures"
    dest.mkdir(exist_ok=True)
    fig,ax=plt.subplots(layout="constrained")
    ax.plot(np.arange(64),paths,lw=.7,alpha=.6)
    means=[model.moments(20,i*DT)[0] for i in range(64)]
    ax.plot(means,color="black",label="Conditional mean")
    ax.axhline(50,ls=":",label="Long-run level")
    ax.set(xlabel="Sessions",ylabel="Level (bp)")
    ax.legend()
    fig.savefig(dest/"conditional_paths.png",dpi=140)
    plt.close(fig)
    fig,ax=plt.subplots(layout="constrained")
    for values,label in zip(samples,("4/year","0.25/year")):
        ax.plot(np.sort(values),np.arange(1,len(values)+1)/len(values),label=label)
    ax.set_xscale("symlog",linthresh=60)
    ax.axvline(50,color="black",ls=":")
    ax.set(xlabel="Fitted equilibrium (bp, symmetric log scale)",ylabel="Empirical cumulative share of valid fits")
    ax.legend(title="True speed")
    fig.savefig(dest/"equilibrium_estimates.png",dpi=140)
    plt.close(fig)
    print(checks[-1],corr,variance)
    print([r for r in summaries if r["parameter"] in ("level","half_life")])


if __name__=="__main__":
    main()
