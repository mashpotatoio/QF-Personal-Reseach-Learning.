"""Fixed-fit Treasury OU comparison on exactly the accepted Phase 03C dates."""
import csv
import hashlib
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from experiments.ou import CHAPTER, DT, HORIZONS, from_ar
from experiments.treasury_spreads import DIGESTS, calibration_rows
from experiments.treasury_evaluation import hac_se, scores, write_csv

BASE = Path("03_Brownian_Motion_and_ABM")
PRIVATE = Path("data")


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def fit(levels):
    x,y=levels[:-1],levels[1:]
    phi=np.dot(x-x.mean(),y-y.mean())/np.dot(x-x.mean(),x-x.mean())
    c=y.mean()-phi*x.mean()
    q=np.mean((y-c-phi*x)**2)
    return c,phi,q


def index_unique(rows,fields):
    result={}
    for row in rows:
        key=tuple(row[k] for k in fields)
        if key in result:
            raise ValueError(f"Duplicate key {key}")
        result[key]=row
    return result


def main():
    old=index_unique(read(PRIVATE/"phase03c_forecasts.csv"),("series","origin","target","h"))
    references=index_unique(read(BASE/"forecast_metrics.csv"),("series","h","sample","model"))
    ledger,metrics,fits=[],[],[]
    for name,digest in DIGESTS.items():
        raw=(PRIVATE/(name+".txt")).read_bytes()
        if hashlib.sha256(raw).hexdigest().upper()!=digest:
            raise ValueError("Changed source snapshot")
        text=raw.decode()
        train,_=calibration_rows(text)
        levels=np.array([x for _,x in train])
        c,phi,q=fit(levels)
        model=from_ar(c,phi,q) if 0<phi<1 else None
        fits.append(dict(series=name,n=len(levels)-1,c=c,phi=phi,q=q,compatible=model is not None,
            speed=model.speed if model else "",level=model.level if model else "",
            diffusion=model.diffusion if model else "",stationary_variance=model.stationary_variance if model else "",
            half_life_years=model.half_life if model else ""))
        data,_=calibration_rows(text,"2019-12-31","2025-12-31")
        dates=np.array([d for d,_ in data])
        values=np.array([v for _,v in data])
        assert dates[0]=="2019-12-31"
        for h,n in zip(HORIZONS,(1500,1496,1480,1438)):
            initial,actual=values[:-h],values[h:]
            assert len(initial)==n
            rows=[old.pop((name,o,t,str(h))) for o,t in zip(dates[:-h],dates[h:])]
            def column(key):
                return np.array([float(r[key]) for r in rows])
            np.testing.assert_array_equal(actual,column("observed_bp"))
            np.testing.assert_array_equal(initial,column("persistence_bp"))
            drift=actual-column("abm_bp")
            base=actual-initial
            np.testing.assert_allclose(drift,column("abm_error_bp"),atol=1e-12)
            np.testing.assert_array_equal(base,column("persistence_error_bp"))
            sd=column("forecast_sd_bp")
            assert np.all(sd==sd[0])
            methods=[("ABM",drift,sd[0]),("zero_drift",base,sd[0])]
            if model:
                forecast,var=model.moments(initial,h*DT)
                recursive,rv=initial.copy(),0
                for _ in range(h):
                    recursive,rv=c+phi*recursive,q+phi**2*rv
                np.testing.assert_allclose(recursive,forecast,rtol=1e-12,atol=1e-10)
                np.testing.assert_allclose(rv,var,rtol=1e-12)
                methods.append(("OU",actual-forecast,np.sqrt(var)))
            for i,row in enumerate(rows):
                ledger.append(dict(row,ou_bp=forecast[i] if model else "",ou_sd_bp=np.sqrt(var) if model else ""))
            subsets={"all":np.arange(n),"nonoverlap":np.arange(0,n,h)}
            subsets.update({str(y):np.flatnonzero(np.char.startswith(dates[h:],str(y))) for y in range(2020,2026)})
            for group,idx in subsets.items():
                lag_h=1 if group=="nonoverlap" else h
                for label,err,width in methods:
                    stats=scores(err[idx],base[idx],width,lag_h)
                    if label!="OU":
                        ref=references.pop((name,str(h),group,label))
                        np.testing.assert_allclose(list(stats.values()),[float(ref[k]) for k in stats],
                                                   atol=1e-10,rtol=1e-10)
                    gain=drift[idx]**2-err[idx]**2
                    metrics.append(dict(series=name,h=h,sample=group,model=label,**stats,
                        gain_vs_abm=gain.mean(),hac_vs_abm=hac_se(gain,lag_h)))
    if old or references:
        raise ValueError("Unmatched Phase 03C keys")
    write_csv(CHAPTER/"treasury_fits.csv",fits)
    write_csv(CHAPTER/"treasury_scores.csv",metrics)
    write_csv(PRIVATE/"phase05b_forecasts.csv",ledger)
    plot(metrics)
    for r in fits:
        print(r)
    for r in metrics:
        if r["model"]=="OU" and r["sample"]=="all":
            print(r["series"],r["h"],*[round(r[k],3) for k in ("rmse","r2","gain_vs_abm","hac_vs_abm","cover95")])


def plot(metrics):
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout="constrained")
    for col,series in enumerate(DIGESTS):
        for model in ("OU","ABM","zero_drift"):
            rows=[r for r in metrics if (r["series"],r["model"],r["sample"])==(series,model,"all")]
            if not rows:
                continue
            label="Persistence / zero drift" if model=="zero_drift" else model
            for ax,key in zip(axes[:,col],("rmse","cover95")):
                ax.plot([r["h"] for r in rows],[r[key] for r in rows],marker="o",label=label)
                ax.set_xlabel("Horizon (observations)")
        axes[0,col].set_title(series)
        axes[0,col].set_ylabel("RMSE (bp)")
        axes[1,col].set_ylabel("95% prediction interval coverage")
        axes[1,col].axhline(.95,color="black",ls=":")
        axes[0,col].legend()
    fig.savefig(CHAPTER/"figures/treasury_comparison.png",dpi=140)
    plt.close(fig)


if __name__=="__main__":
    main()
