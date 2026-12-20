"""Fixed-parameter ABM evaluation. Units bp, horizon in observed changes."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import NormalDist

import numpy as np
import matplotlib.pyplot as plt
from experiments.treasury_spreads import CHAPTER, DIGESTS, calibration_rows

HORIZONS = (1,5,21,63)
NORMAL = NormalDist()


def hac_se(d,h):
    """Bartlett HAC standard error of the mean paired squared-loss difference."""
    n=len(d)
    lag=min(n-1,max(5,h-1))
    z=d-d.mean()
    variance=np.dot(z,z)/n
    for k in range(1,lag+1):
        variance += 2*(1-k/(lag+1))*np.dot(z[k:],z[:-k])/n
    return np.sqrt(max(variance,0)/n)


def scores(errors,baseline,sd,h):
    z=errors/sd
    centered=z-z.mean()
    scale=z.std()
    loss=baseline**2-errors**2
    mse=np.mean(errors**2)
    ref=np.mean(baseline**2)
    pit=np.array([NORMAL.cdf(a) for a in z])
    out=dict(n=len(z),mae=np.mean(abs(errors)),rmse=np.sqrt(mse),bias=errors.mean(),
             relative_rmse=np.sqrt(mse/ref),r2=1-mse/ref,
             loss_gain=loss.mean(),hac_se=hac_se(loss,h),
             z_mean=z.mean(),z_sd=z.std(ddof=1),z_skew=np.mean((centered/scale)**3),
             z_excess=np.mean((centered/scale)**4)-3,
             nll=np.log(sd*np.sqrt(2*np.pi))+np.mean(z**2)/2,pit_mean=pit.mean())
    counts=np.histogram(pit,bins=np.linspace(0,1,11))[0]
    out.update({f"pit_bin_{i}":int(v) for i,v in enumerate(counts)})
    for pct in (90,95):
        q=NORMAL.inv_cdf((1+pct/100)/2)
        out.update({f"cover{pct}":np.mean(abs(z)<=q),f"lower{pct}":np.mean(z < -q),
                    f"upper{pct}":np.mean(z>q),f"width{pct}":2*q*sd})
    return out


def write_csv(path,rows):
    with path.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    params=json.loads((CHAPTER/"calibration.json").read_text())
    summary,ledger=[],[]
    images=[plt.subplots(1,2,figsize=(11,4),layout="constrained") for _ in range(9)]
    for col,(name,digest) in enumerate(DIGESTS.items()):
        raw=Path("data",name+".txt").read_bytes()
        if hashlib.sha256(raw).hexdigest().upper()!=digest:
            raise ValueError("Unexpected FRED snapshot")
        rows,_=calibration_rows(raw.decode(),"2019-12-31","2025-12-31")
        dates=np.array([r[0] for r in rows],dtype="datetime64[D]")
        levels=np.array([r[1] for r in rows])
        if str(dates[0])!="2019-12-31":
            raise ValueError("Missing calibration-end origin")
        panels=[axes[col] for _,axes in images]
        full=[]
        for h in HORIZONS:
            target=dates[h:]
            baseline=levels[h:]-levels[:-h]
            drift=params[name]["annual_drift_bp"]*h/252
            sd=params[name]["annual_vol_bp"]*np.sqrt(h/252)
            error=baseline-drift
            years=target.astype("datetime64[Y]").astype(int)+1970
            subsets={"all":np.arange(len(error)),"nonoverlap":np.arange(0,len(error),h)}
            subsets.update({str(y):np.flatnonzero(years==y) for y in np.unique(years)})
            for group,idx in subsets.items():
                for model,err in (("ABM",error),("zero_drift",baseline)):
                    summary.append(dict(series=name,h=h,sample=group,model=model,
                                        **scores(err[idx],baseline[idx],sd,1 if group=="nonoverlap" else h)))
            full.append(next(r for r in reversed(summary) if r["model"]=="ABM" and r["sample"]=="all"))
            for i,date in enumerate(target):
                ledger.append(dict(series=name,h=h,origin=str(dates[i]),target=str(date),
                    observed_bp=levels[h+i],persistence_bp=levels[i],abm_bp=levels[i]+drift,
                    forecast_sd_bp=sd,abm_error_bp=error[i],persistence_error_bp=baseline[i]))
            if h==21:
                panels[0].plot(target,levels[h:],label="Observed",lw=.7)
                panels[0].plot(target,levels[:-h]+drift,label="Forecast",lw=.7)
                panels[0].legend()
                panels[4].hist(error/sd,bins=40,density=True)
                x=np.linspace(-4,4,101)
                panels[4].plot(x,np.exp(-x*x/2)/np.sqrt(2*np.pi))
                panels[5].hist([NORMAL.cdf(v) for v in error/sd],bins=np.linspace(0,1,11),density=True)
                panels[5].axhline(1,color="black")
                panels[6].plot(target[62:],np.convolve(error,np.ones(63)/63,"valid"),lw=.8)
        peers=[r for r in summary if r["series"]==name and r["sample"]=="all" and r["model"]=="zero_drift"]
        for ax,key in ((panels[1],"rmse"),(panels[2],"r2"),(panels[3],"cover95"),(panels[8],"lower95")):
            ax.plot(HORIZONS,[r[key] for r in full],"o-",label="ABM" if key!="lower95" else "Lower")
            if key=="rmse":
                ax.plot(HORIZONS,[r[key] for r in peers],"s--",label="Persistence")
            if key=="lower95":
                ax.plot(HORIZONS,[r["upper95"] for r in full],"s--",label="Upper")
                ax.axhline(.025,ls=":")
            if key=="cover95":
                ax.axhline(.95,ls=":")
            if key=="r2":
                ax.axhline(0,ls=":")
            ax.set_xlabel("Horizon (observations)")
            ax.legend()
        matrix=[[next(r["cover95"] for r in summary if r["series"]==name and r["h"]==h
                      and r["sample"]==str(y) and r["model"]=="ABM") for h in HORIZONS] for y in range(2020,2026)]
        ax=panels[7]
        im=ax.imshow(matrix,vmin=0,vmax=1,aspect="auto")
        ax.set_xticks(range(4),HORIZONS)
        ax.set_yticks(range(6),range(2020,2026))
        ax.set_xlabel("Forecast horizon")
        images[7][0].colorbar(im,ax=ax,label="Coverage")
        for ax,label in zip(panels,("21-step spread (bp)","RMSE (bp)","OOS R²","95% interval coverage",
                  "Density of 21-step standardized errors","21-step PIT density","63-origin mean 21-step error (bp)",
                  "Target year","95% tail exceedance share")):
            ax.set_title(name)
            ax.set_ylabel(label)
    for (fig,_),label in zip(images,("forecast","rmse","r2","coverage","residuals","pit","rolling_error","annual_coverage","tails")):
        fig.savefig(CHAPTER/"figures"/("evaluation_"+label+".png"),dpi=130)
        plt.close(fig)
    write_csv(Path("data/phase03c_forecasts.csv"),ledger)
    write_csv(CHAPTER/"forecast_metrics.csv",summary)


if __name__=="__main__":
    main()
