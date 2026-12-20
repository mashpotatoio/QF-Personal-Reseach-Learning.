"""Frozen ABM checkpoint. Time in years and spreads in basis points."""
from pathlib import Path
import json
from statistics import NormalDist
import matplotlib.pyplot as plt
import numpy as np

CHAPTER = Path("03_Brownian_Motion_and_ABM")
STEPS = 252
PATHS = 100000


def moments(t, initial=50., drift=20., volatility=40.):
    return initial + drift*t, volatility**2*t


def simulate():
    rng = np.random.default_rng(42)
    t = np.arange(STEPS+1)/STEPS
    terminals, middle, qvs = [], [], []
    sums = np.zeros_like(t)
    squares = np.zeros_like(t)
    max_error = 0.
    for start in range(0,PATHS,1000):
        dw = rng.standard_normal((1000,STEPS))/np.sqrt(STEPS)
        w = np.column_stack((np.zeros(1000),dw.cumsum(axis=1)))
        if start == 0:
            paths = w[:8].copy()
        sums += w.sum(axis=0)
        squares += (w*w).sum(axis=0)
        terminals.extend(w[:,-1])
        middle.extend(w[:,STEPS//2])
        qvs.append([np.sum(np.diff(w[:,::stride],axis=1)**2,axis=1) for stride in (63,21,7,1)])
        exact = 50+20*t[1:]+40*w[:,1:]
        euler = 50+np.cumsum(20/STEPS+40*dw,axis=1)
        max_error = max(max_error,float(np.abs(exact-euler).max()))
    variance = (squares-sums**2/PATHS)/(PATHS-1)
    terminal = 70+40*np.array(terminals)
    qv = np.concatenate(qvs,axis=1)
    report = dict(mean_bp=terminal.mean(),variance_bp2=terminal.var(ddof=1),
                  quantiles_bp=np.percentile(terminal,[5,50,95]).tolist(),
                  probability_negative=float(np.mean(terminal<0)),max_euler_error_bp=max_error,
                  covariance_half_one=np.cov(middle,terminals)[0,1],brownian_variance=variance[-1],
                  increment_mean=sums[-1]/(PATHS*STEPS),
                  increment_second_moment=qv[-1].mean()/STEPS,
                  qv_steps=[4,12,36,252],qv_mean=qv.mean(axis=1).tolist(),
                  qv_rmse=np.sqrt(np.mean((qv-1)**2,axis=1)).tolist(),
                  mc_prefix_means={str(n):terminal[:n].mean() for n in (100,1000,10000,100000)})
    return report,t,paths,variance,terminal


def main():
    report,t,w,variance,end = simulate()
    assert abs(report["mean_bp"]-70)<5*40/np.sqrt(PATHS)
    assert abs(report["variance_bp2"]-1600)<5*1600*np.sqrt(2/(PATHS-1))
    assert abs(report["covariance_half_one"]-.5)<5*np.sqrt(.75/PATHS)
    assert report["max_euler_error_bp"]<1e-10
    dest=CHAPTER/"figures"
    dest.mkdir(parents=True,exist_ok=True)
    def save(name,x,y):
        plt.xlabel(x)
        plt.ylabel(y)
        plt.tight_layout()
        plt.savefig(dest/(name+".png"),dpi=125)
        plt.close()
    rng=np.random.default_rng(42)
    for n in (16,64,256):
        walk=np.r_[0,rng.choice([-1,1],n).cumsum()]/np.sqrt(n)
        plt.step(np.arange(n+1)/n,walk,where="post",label=f"{n} steps")
    plt.legend()
    save("random_walk_scaling","Years","Scaled walk")
    plt.plot(t,w.T)
    save("brownian_paths","Years","Brownian displacement")
    def density(values,mu,sd,name,label):
        plt.hist(values,bins=45,density=True,alpha=.6)
        x=np.linspace(mu-4*sd,mu+4*sd)
        plt.plot(x,np.exp(-.5*((x-mu)/sd)**2)/(sd*np.sqrt(2*np.pi)),label="Analytical normal")
        plt.legend()
        save(name,label,"Density")
    density(np.diff(w,axis=1).ravel()*np.sqrt(STEPS),0,1,"increment_distribution","Standardized increment")
    for name,observed,expected,label in (("variance_vs_time",variance,t,"Variance"),
            ("sqrt_time_scaling",np.sqrt(variance),np.sqrt(t),"Standard deviation")):
        plt.plot(t,observed,label="Monte Carlo")
        plt.plot(t,expected,"--",label="Analytical")
        plt.legend()
        save(name,"Years",label)
    n=np.array(report["qv_steps"])
    plt.loglog(n,report["qv_rmse"],"o-",label="Measured")
    plt.loglog(n,np.sqrt(2/n),"--",label="Analytical")
    plt.legend()
    save("quadratic_variation","Grid steps","RMS deviation from one year")
    plt.plot(t,(50+20*t+40*w).T)
    save("abm_sample_paths","Years","Spread (bp)")
    for parameter,values in (("drift",(-20,0,20)),("volatility",(10,25,40))):
        for value in values:
            drift=value if parameter=="drift" else 20
            vol=value if parameter=="volatility" else 40
            plt.plot(t,50+drift*t+vol*w[0],label=str(value))
        plt.legend(title=parameter+" (bp/year)" if parameter=="drift" else "Volatility (bp/√year)")
        save(parameter+"_sensitivity","Years","Spread (bp)")
    density(end,70,40,"abm_terminal_distribution","Terminal spread (bp)")
    mu,var=moments(t)
    band=NormalDist().inv_cdf(.975)*np.sqrt(var)
    plt.fill_between(t,mu-band,mu+band,alpha=.25,label="95% pointwise prediction interval")
    plt.plot(t,mu,label="Expected spread")
    plt.legend()
    save("abm_expectation_bands","Years","Spread (bp)")
    n=np.array([100,1000,10000,100000])
    plt.errorbar(n,[end[:k].mean() for k in n],yerr=1.96*40/np.sqrt(n),fmt="o",label="Mean ± 1.96 SE")
    plt.axhline(70,ls="--",label="Analytical mean")
    plt.xscale("log")
    plt.legend()
    save("monte_carlo_convergence","Paths","Mean spread (bp)")
    (CHAPTER/"synthetic_results.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report))


if __name__=="__main__":
    main()
