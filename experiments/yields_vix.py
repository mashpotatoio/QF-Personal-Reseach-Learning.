"""Phase 05C. Fixed-parameter forecasts on each FRED series' observation clock."""
import hashlib
import json
from math import log, pi
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from experiments.ou import CHAPTER, DT, HORIZONS, from_ar
from experiments.treasury_evaluation import NORMAL, hac_se, write_csv
from experiments.treasury_ou import PRIVATE, fit, read
from experiments.treasury_spreads import calibration_rows

CASES = (("DGS2","raw"),("DGS10","raw"),("VIXCLS","raw"),("VIXCLS","log"))
LEDGER = PRIVATE/"phase05c_forecasts.csv"
PREFIX = CHAPTER/"yields_vix"
MODELS = ("ABM","zero_drift","OU")


def inputs(series):
    path = PRIVATE/f"05c-{series}.txt"
    meta = json.loads(path.with_suffix(".txt.json").read_text(encoding="utf-8-sig"))
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest().upper()!=meta["sha256"]:
        raise ValueError(f"Snapshot changed: {series}")
    factor = 1 if series=="VIXCLS" else 100
    rows,missing = calibration_rows(raw.decode(),"2010-01-01","2025-12-31",factor=factor)
    dates = np.array([d for d,_ in rows])
    x = np.array([v for _,v in rows])
    if not np.all(np.isfinite(x)) or (series=="VIXCLS" and np.any(x<=0)):
        raise ValueError("Invalid level")
    meta.update(series=series,missing_markers=missing,unit="index points" if factor==1 else "bp",
                first=dates[0],last=dates[-1])
    return dates,x,meta


def original_mean(m,v,scale):
    return np.exp(m+v/2) if scale=="log" else m


def forecasts(series,scale):
    dates,levels,meta=inputs(series)
    cutoff=np.searchsorted(dates,"2020-01-01")
    data=np.log(levels) if scale=="log" else levels
    train=data[:cutoff]
    c,phi,q=fit(train)
    ou=from_ar(c,phi,q) if 0<phi<1 else None
    diffs=np.diff(train)
    drift=diffs.mean()
    noise=diffs.var(ddof=1)
    params=dict(series=series,scale=scale,n_changes=len(diffs),first=dates[0],last=dates[cutoff-1],
                c=c,phi=phi,q=q,compatible=ou is not None,speed=ou.speed if ou else "",
                theta=ou.level if ou else "",diffusion=ou.diffusion if ou else "",
                stationary_variance=ou.stationary_variance if ou else "",half_life=ou.half_life if ou else "",
                abm_change_mean=drift,abm_change_variance=noise)
    rows=[]
    for h in HORIZONS:
        origins=np.arange(cutoff-1,len(data)-h)
        targets=origins+h
        assert len(origins)==len(data)-cutoff+1-h and dates[targets[0]]>="2020-01-01"
        x=data[origins]
        predictions={"ABM":(x+h*drift,h*noise),"zero_drift":(x,h*noise)}
        if ou:
            m,v=ou.moments(x,h*DT)
            recur,rv=x.copy(),0.
            for _ in range(h):
                recur,rv=c+phi*recur,q+phi**2*rv
            np.testing.assert_allclose(recur,m,rtol=1e-12,atol=1e-10)
            np.testing.assert_allclose(rv,v,rtol=1e-12)
            predictions["OU"]=(m,v)
        for i,(o,t) in enumerate(zip(origins,targets)):
            row=dict(series=series,scale=scale,h=h,origin=dates[o],target=dates[t],origin_level=levels[o],actual=levels[t])
            for model in MODELS:
                if model in predictions:
                    m,v=predictions[model]
                    row.update({model+"_m":m[i],model+"_v":v,model+"_point":original_mean(m[i],v,scale)})
                else:
                    row.update({model+k:"" for k in ("_m","_v","_point")})
            rows.append(row)
    return params,rows,meta


def groups(rows):
    yield "all",np.arange(len(rows))
    yield "nonoverlap",np.arange(0,len(rows),int(rows[0]["h"]))
    years=np.array([r["target"][:4] for r in rows])
    for year in sorted(set(years)):
        yield year,np.flatnonzero(years==year)


def score(rows):
    series,scale,h=rows[0]["series"],rows[0]["scale"],int(rows[0]["h"])
    def col(k):
        return np.array([float(r[k]) for r in rows])
    actual=col("actual")
    origin=col("origin_level")
    persistence=actual-origin
    abm=actual-col("ABM_point")
    output=[]
    for model in (*MODELS,"persistence"):
        if model!="persistence" and rows[0][model+"_m"]=="":
            continue
        point=origin if model=="persistence" else col(model+"_point")
        errors=actual-point
        for group,idx in groups(rows):
            err=errors[idx]
            ref=persistence[idx]
            r=dict(series=series,scale=scale,h=h,model=model,sample=group,n=len(idx),
                mae=np.mean(abs(err)),rmse=np.sqrt(np.mean(err**2)),bias=err.mean(),
                relative_rmse=np.sqrt(np.mean(err**2)/np.mean(ref**2)),r2=1-np.mean(err**2)/np.mean(ref**2))
            for label,benchmark in (("persistence",ref),("abm",abm[idx])):
                d=benchmark**2-err**2
                gain=d.mean()
                se=hac_se(d,h) if group!="nonoverlap" else None
                r.update({label+"_gain":gain,label+"_se":se,label+"_lo":gain-1.96*se if se is not None else None,
                          label+"_hi":gain+1.96*se if se is not None else None})
            if model!="persistence":
                y=actual[idx]
                m=col(model+"_m")[idx]
                v=col(model+"_v")[idx]
                z=((np.log(y) if scale=="log" else y)-m)/np.sqrt(v)
                pits=np.array([NORMAL.cdf(value) for value in z])
                hist=np.histogram(pits,np.linspace(0,1,11))[0]
                assert hist.sum()==len(idx)
                std=z.std()
                zz=(z-z.mean())/std
                r.update(nll=np.mean((np.log(2*pi*v)+z*z)/2+(np.log(y) if scale=="log" else 0)),
                         pit_mean=pits.mean(),z_mean=z.mean(),z_sd=z.std(ddof=1),
                         z_skew=np.mean(zz**3),z_excess=np.mean(zz**4)-3,
                         prob_below_zero=np.mean([NORMAL.cdf(-a/b) for a,b in zip(m,np.sqrt(v))])
                         if series=="VIXCLS" and scale=="raw" else None)
                r.update({f"pit_{i}":count for i,count in enumerate(hist)})
                for pct in (90,95):
                    half=NORMAL.inv_cdf((1+pct/100)/2)*np.sqrt(v)
                    lo,hi=m-half,m+half
                    if scale=="log":
                        lo,hi=np.exp(lo),np.exp(hi)
                    lower=np.mean(y<lo)
                    upper=np.mean(y>hi)
                    cover=np.mean((y>=lo)&(y<=hi))
                    assert np.isclose(lower+upper+cover,1)
                    r.update({f"cover{pct}":cover,f"lower{pct}":lower,f"upper{pct}":upper,
                              f"width{pct}":np.mean(hi-lo)})
            output.append(r)
    return output


def plots(ledger,summary):
    fig,axes=plt.subplots(3,1,figsize=(10,8),layout="constrained")
    for ax,series in zip(axes,("DGS2","DGS10","VIXCLS")):
        dates,x,meta=inputs(series)
        ax.plot(dates.astype("datetime64[D]"),x,lw=.6)
        ax.axvline(np.datetime64("2020-01-01"),color="black",ls="--")
        ax.set_ylabel(series+" ("+meta["unit"]+")")
    axes[0].set_title("Calibration ends in 2019; dashed line starts the holdout")
    save(fig,"levels")
    fig,axes=plt.subplots(4,2,figsize=(11,12),layout="constrained")
    fig2,diag=plt.subplots(4,2,figsize=(13,12),layout="constrained")
    for i,(series,scale) in enumerate(CASES):
        for model in MODELS:
            subset=[r for r in summary if (r["series"],r["scale"],r["sample"],r["model"])==(series,scale,"all",model)]
            if not subset: continue
            for ax,key in zip(axes[i],("relative_rmse","cover95")):
                ax.plot(HORIZONS,[r[key] for r in subset],"o-",label=model)
                ax.set_xlabel("Horizon (observations)")
        axes[i,0].set_ylabel(f"{series} {scale}: relative RMSE")
        axes[i,1].set_ylabel("95% coverage")
        axes[i,0].axhline(1,color="black",ls=":")
        axes[i,1].axhline(.95,color="black",ls=":")
        group=[r for r in ledger if (r["series"],r["scale"],int(r["h"]))==(series,scale,21)]
        col=lambda k: np.array([float(r[k]) for r in group])
        model="OU" if group[0]["OU_m"]!="" else "ABM"
        m,v=col(model+"_m"),col(model+"_v")
        dates=np.array([r["target"] for r in group],dtype="datetime64[D]")
        y=col("actual")
        lo,hi=m-1.95996398454*np.sqrt(v),m+1.95996398454*np.sqrt(v)
        if scale=="log": lo,hi=np.exp(lo),np.exp(hi)
        diag[i,0].fill_between(dates,lo,hi,alpha=.3,label="95% interval")
        diag[i,0].plot(dates,y,lw=.6,label="Actual")
        diag[i,0].plot(dates,col(model+"_point"),lw=.6,label="Mean")
        diag[i,0].set_title(f"{series} {scale}, 21-step {model}")
        diag[i,0].set_ylabel("bp" if series.startswith("DGS") else "VIX points")
        z=((np.log(y) if scale=="log" else y)-m)/np.sqrt(v)
        diag[i,1].hist([NORMAL.cdf(a) for a in z],bins=np.linspace(0,1,11),density=True)
        diag[i,1].axhline(1,color="black",ls=":")
        diag[i,1].set_xlabel("Probability integral transform")
    axes[0,0].legend()
    diag[0,0].legend()
    save(fig,"scores")
    save(fig2,"bands_pit")
    fig,ax=plt.subplots(layout="constrained")
    for scale in ("raw","log"):
        group=[r for r in summary if (r["series"],r["scale"],r["sample"],r["model"])==("VIXCLS",scale,"all","OU")]
        if group: ax.plot(HORIZONS,[r["rmse"] for r in group],"o-",label=scale+" OU")
    group=[r for r in summary if (r["series"],r["scale"],r["sample"],r["model"])==("VIXCLS","raw","all","persistence")]
    ax.plot(HORIZONS,[r["rmse"] for r in group],"--",label="Persistence")
    ax.set(xlabel="Horizon (observations)",ylabel="VIX RMSE (index points)")
    ax.legend()
    save(fig,"vix_scale")


def save(fig,label):
    fig.savefig(CHAPTER/"figures"/("yields_vix_"+label+".png"),dpi=130)
    plt.close(fig)


def main():
    fits,ledger,provenance=[],[],{}
    for series,scale in CASES:
        p,rows,meta=forecasts(series,scale)
        fits.append(p)
        ledger.extend(rows)
        provenance[series]=meta
    write_csv(PREFIX.with_name("yields_vix_fits.csv"),fits)
    write_csv(LEDGER,ledger)
    ledger=read(LEDGER)
    keys={(r["series"],r["scale"],r["origin"],r["target"],r["h"]) for r in ledger}
    if len(keys)!=len(ledger): raise ValueError("Duplicated forecast")
    vix_keys=lambda scale:{k[2:] for k in keys if k[:2]==("VIXCLS",scale)}
    assert vix_keys("raw")==vix_keys("log")
    summary=[]
    for series,scale in CASES:
        for h in HORIZONS:
            block=[r for r in ledger if (r["series"],r["scale"],int(r["h"]))==(series,scale,h)]
            summary.extend(score(block))
    columns=dict.fromkeys(k for r in summary for k in r)
    write_csv(CHAPTER/"yields_vix_scores.csv",[columns|r for r in summary])
    (CHAPTER/"yields_vix_sources.json").write_text(json.dumps(provenance,indent=2)+"\n",encoding="utf8")
    plots(ledger,summary)
    for f in fits: print(f["series"],f["scale"],f["phi"],f["half_life"])
    for r in summary:
        if r["model"]=="OU" and r["sample"]=="all" and r["h"]==63:
            print(r["series"],r["scale"],r["n"],r["rmse"],r["r2"],r["cover95"],r["prob_below_zero"])


if __name__=="__main__":
    main()
