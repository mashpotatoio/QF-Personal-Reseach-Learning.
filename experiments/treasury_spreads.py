"""Frozen 2010-2019 Treasury spread calibration; one step per valid observation."""
import hashlib
import json
import re
from pathlib import Path
from statistics import NormalDist

import matplotlib.pyplot as plt
import numpy as np

CHAPTER = Path("03_Brownian_Motion_and_ABM")
DIGESTS = {
    "T10Y2Y": "234D3077186360E430459DA2905CC2F92841B2BD4600B484A5AAE3D5AD2D1FD3",
    "T10Y3M": "79A2FA7D5D1042DDE2556937FF0301B1711931D76F35281DF12F0CF57F6C8904",
}


def calibration_rows(text, start="2010-01-01", end="2019-12-31", factor=100):
    rows = []
    missing = 0
    previous = ""
    for date, token in re.findall(r"#(\d{4}-\d{2}-\d{2})\|\s*([^\s<]+)", text):
        if not start <= date <= end:
            continue
        if date <= previous:
            raise ValueError("Duplicate or unsorted calibration date")
        previous = date
        if token == ".":
            missing += 1
        else:
            rows.append((date, round(factor*float(token),8)))
    if len(rows) < 2:
        raise ValueError("Insufficient in-window observations")
    return rows, missing


def main():
    fig, axes = plt.subplots(6,2,figsize=(12,16),layout="constrained")
    stability,extra = plt.subplots(4,2,figsize=(12,12),layout="constrained")
    results = {}
    normal = NormalDist()
    for col,(series,digest) in enumerate(DIGESTS.items()):
        raw = Path("data",series+".txt").read_bytes()
        if hashlib.sha256(raw).hexdigest().upper() != digest:
            raise ValueError("Source snapshot changed: "+series)
        rows,missing = calibration_rows(raw.decode("utf-8"))
        dates = np.array([r[0] for r in rows],dtype="datetime64[D]")
        levels = np.array([r[1] for r in rows])
        changes = np.diff(levels)
        m,sd = changes.mean(),changes.std(ddof=1)
        z = (changes-m)/changes.std()
        rolling = np.lib.stride_tricks.sliding_window_view(changes,63).std(axis=1,ddof=1)*np.sqrt(252)
        acf = [np.corrcoef(changes[:-lag],changes[lag:])[0,1] for lag in range(1,22)]
        results[series] = dict(first=str(dates[0]),last=str(dates[-1]),levels=len(levels),
            missing_markers=missing,changes=len(changes),level_mean_bp=levels.mean(),
            level_variance_bp2=levels.var(ddof=1),daily_mean_bp=m,daily_variance_bp2=sd**2,
            annual_drift_bp=252*m,annual_vol_bp=sd*np.sqrt(252),skewness=np.mean(z**3),
            excess_kurtosis=np.mean(z**4)-3,lag1=acf[0],
            rolling_vol_range=[rolling.min(),rolling.max()],
            largest_absolute_changes=[(str(dates[i+1]),changes[i]) for i in np.argsort(-np.abs(changes),kind="stable")[:5]])
        windows = np.lib.stride_tricks.sliding_window_view(changes,252)
        vol252 = windows.std(axis=1,ddof=1)*np.sqrt(252)
        drift252 = windows.mean(axis=1)*252
        gaps,counts = np.unique(np.diff(dates).astype(int),return_counts=True)
        squared_acf = [np.corrcoef(changes[:-k]**2,changes[k:]**2)[0,1] for k in range(1,22)]
        assert np.isclose(changes.sum(),levels[-1]-levels[0])
        results[series].update(iid_drift_se=252*sd/np.sqrt(len(changes)),
            net_change_bp=changes.sum(),level_median_bp=np.median(levels),change_median_bp=np.median(changes),
            calendar_gap_counts=dict(zip(map(str,gaps),map(int,counts))),
            squared_change_acf=squared_acf,change_acf=acf,
            annual_rolling_vol_range=[vol252.min(),vol252.max()],
            annual_rolling_drift_range=[drift252.min(),drift252.max()])
        ax=extra[:,col]
        ax[0].set_title(series)
        ax[0].step(np.sort(changes),np.arange(1,len(z)+1)/len(z),where="post",label="Empirical")
        x=np.linspace(changes.min(),changes.max(),300)
        ax[0].plot(x,[normal.cdf((v-m)/sd) for v in x],label="Fitted normal")
        ax[0].set_xlabel("Change (bp)")
        ax[0].set_ylabel("Cumulative probability")
        ax[0].legend()
        ax[1].bar(range(1,22),squared_acf)
        ax[1].set_ylabel("Squared-change correlation")
        ax[1].set_xlabel("Observation lag")
        ax[2].plot(dates[63:],rolling,label="63 observations")
        ax[2].plot(dates[252:],vol252,label="252 observations")
        ax[2].set_ylabel("Volatility (bp/√year)")
        ax[2].legend()
        ax[3].plot(dates[252:],drift252)
        ax[3].set_ylabel("252-change drift (bp/year)")
        panels = axes[:,col]
        panels[0].set_title(series+" | calibration")
        panels[0].plot(dates,levels,lw=.7)
        panels[1].plot(dates[1:],changes,lw=.5)
        panels[2].hist(changes,bins=np.arange(changes.min()-.5,changes.max()+1.5),density=True)
        x=np.linspace(changes.min(),changes.max(),200)
        panels[2].plot(x,np.exp(-.5*((x-m)/sd)**2)/(sd*np.sqrt(2*np.pi)))
        theoretical=np.array([normal.inv_cdf((i+.5)/len(z)) for i in range(len(z))])
        panels[3].plot(theoretical,np.sort(changes),".",ms=2)
        panels[3].plot(theoretical,m+sd*theoretical)
        panels[4].bar(range(1,22),acf)
        panels[5].plot(dates[63:],rolling,lw=.8)
        for ax,label in zip(panels,["Level (bp)","Change (bp)","Density per bp","Observed quantile (bp)","Change autocorrelation","63-change vol (bp/√year)"]):
            ax.set_ylabel(label)
        panels[2].set_xlabel("Spread change (bp)")
        panels[3].set_xlabel("Standard normal quantile")
        panels[4].set_xlabel("Observation lag")
    fig.savefig(CHAPTER/"figures/treasury_calibration.png",dpi=145)
    plt.close(fig)
    stability.savefig(CHAPTER/"figures/treasury_stability.png",dpi=145)
    plt.close(stability)
    out=json.dumps(results,indent=2,allow_nan=False)
    (CHAPTER/"calibration.json").write_text(out+"\n",encoding="utf-8")
    print(out)


if __name__=="__main__":
    main()



