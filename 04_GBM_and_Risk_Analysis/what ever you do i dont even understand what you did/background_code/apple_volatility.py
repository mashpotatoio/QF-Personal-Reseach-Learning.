"""Phase 04B historical-only controls. Never modifies accepted Phase 04 outputs."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import json
from math import ceil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.special import ndtr, ndtri
from experiments.apple_gbm import source, write
CHAPTER = Path(__file__).resolve().parents[1]

DEST=CHAPTER/'figures'/'phase_04b'
MU=.27191741093243366
HORIZONS=(7,30,60,90)


def estimates(returns, fixed, window=60, decay=.94):
    """Entry i includes return i, available at its closing forecast origin."""
    r=np.asarray(returns,float)
    if r.ndim!=1 or not np.all(np.isfinite(r)) or len(r)<252 or not isinstance(window,int) or isinstance(window,bool) or window<2 or not 0<decay<1 or not np.isfinite(fixed) or fixed<=0:
        raise ValueError('Invalid variance inputs')
    rolling=np.full(len(r),np.nan)
    ewma=np.full(len(r),np.nan)
    for i in range(window-1,len(r)):
        rolling[i]=252*np.var(r[i-window+1:i+1],ddof=1)
    ewma[251]=252*np.mean(r[:252]**2)
    for i in range(252,len(r)):
        ewma[i]=decay*ewma[i-1]+(1-decay)*252*r[i]**2
    return {'fixed':np.full(len(r),fixed),'rolling'+str(window):rolling,'EWMA':ewma}


def targets(dates, days):
    d=np.asarray(dates,dtype='datetime64[D]')
    if d.ndim!=1 or np.any(np.isnat(d)) or np.any(np.diff(d).astype(int)<=0) or not isinstance(days,int) or isinstance(days,bool) or days<=0:
        raise ValueError('Invalid dates/horizon')
    return np.searchsorted(d,d+np.timedelta64(days,'D'))


def distribution(spot,mu,variance,exposure,shocks):
    """variance is integrated log variance; exposure is drift years."""
    if spot<=0 or variance<0 or exposure<0 or not np.all(np.isfinite((spot,mu,variance,exposure))) or not np.all(np.isfinite(shocks)):
        raise ValueError('Invalid GBM inputs')
    return spot*np.exp(mu*exposure-variance/2+np.sqrt(variance)*np.asarray(shocks))


def matched_iv_variance(origins,targets_,observations):
    """Strict origin-time IV bridge. Each observation is (asof, expiry_years, ATM vols).

    Timestamps must be UTC datetime64[s]; maturities/vols must already satisfy
    the documented quote/dividend/rights gate. No nearest-date or stale backfill.
    """
    from experiments.implied_volatility import total_variance_iv
    origins=np.asarray(origins,dtype='datetime64[s]')
    ends=np.asarray(targets_,dtype='datetime64[s]')
    if origins.ndim!=1 or ends.shape!=origins.shape or len(observations)!=len(origins):
        raise ValueError('Unmatched IV sample')
    result=[]
    for origin,end,(asof,maturities,vols) in zip(origins,ends,observations):
        stamp=np.datetime64(asof,'s')
        if np.isnat(origin) or np.isnat(end) or np.isnat(stamp) or stamp!=origin or end<=origin:
            raise ValueError('IV must be available at the exact forecast origin')
        years=float((end-origin)/np.timedelta64(1,'s'))/(365*86400)
        iv=total_variance_iv(maturities,vols,years)
        result.append(iv*iv*years)
    return np.array(result)


def scores(actual,spot,mu,variance,exposure):
    y,s,v,t=np.broadcast_arrays(actual,spot,variance,exposure)
    if not np.isfinite(mu) or np.any(y<=0) or np.any(s<=0) or np.any(v<=0) or np.any(t<=0) or not np.all(np.isfinite([y,s,v,t])):
        raise ValueError('Invalid score inputs')
    m=mu*t-v/2
    z=(np.log(y/s)-m)/np.sqrt(v)
    out={'nll':np.log(y)+.5*np.log(2*np.pi*v)+z*z/2,'pit':ndtr(z)}
    for coverage in (.5,.9,.95):
        alpha=1-coverage
        q=ndtri(1-alpha/2)
        lo=s*np.exp(m-q*np.sqrt(v)); hi=s*np.exp(m+q*np.sqrt(v))
        tag=str(int(100*coverage))
        out['coverage'+tag]=((y>=lo)&(y<=hi)).astype(float)
        out['width'+tag]=hi-lo
        out['interval_score'+tag]=hi-lo+2/alpha*(np.maximum(lo-y,0)+np.maximum(y-hi,0))
    out['lower_tail']=(out['pit']<.025).astype(float)
    out['upper_tail']=(out['pit']>.975).astype(float)
    return out


def paired_interval(difference,block,reps=2000,seed=42):
    """Moving-block percentile interval, preserving order inside each sampled block."""
    d=np.asarray(difference,float)
    if d.ndim!=1 or len(d)<2 or not np.all(np.isfinite(d)) or not 1<=block<=len(d) or reps<2:
        raise ValueError('Invalid bootstrap inputs')
    rng=np.random.default_rng(seed)
    starts=rng.integers(0,len(d)-block+1,size=(reps,ceil(len(d)/block)))
    indices=(starts[:,:,None]+np.arange(block)).reshape(reps,-1)[:,:len(d)]
    return np.quantile(d[indices].mean(axis=1),[.025,.975])


def save(fig,name):
    DEST.mkdir(parents=True,exist_ok=True)
    fig.savefig(DEST/(name+'.png'),dpi=180,bbox_inches='tight')
    plt.close(fig)


def main():
    dates,p=source()
    ret=np.diff(np.log(p)); rd=dates[1:]
    train=ret[rd<np.datetime64('2024-01-01')]
    accepted=json.loads((CHAPTER.parent/'calibration.json').read_text())
    fixed=252*np.var(train,ddof=1)
    assert len(train)==2263 and abs(np.sqrt(fixed)-accepted['annual_vol'])<1e-12
    assert abs(252*(train.mean()+train.var(ddof=1)/2)-MU)<1e-12
    models=estimates(ret,fixed)
    for window in (20,252):
        models['rolling'+str(window)]=estimates(ret,fixed,window)['rolling'+str(window)]
    train60=models['rolling60'][rd<np.datetime64('2024-01-01')]
    cut=np.quantile(train60[np.isfinite(train60)],[1/3,2/3])
    rows=[]; ledger=[]; details={}
    for days in HORIZONS:
        target=targets(dates,days)
        origin=np.flatnonzero((dates>=np.datetime64('2023-12-29'))&(target<len(dates)))
        end=target[origin]; sessions=end-origin; time=sessions/252
        actual=p[end]; initial=p[origin]
        # Include exactly returns origin+1,...,target. Index r[j] ends at price j+1.
        cs=np.r_[0.,np.cumsum(ret**2)]
        realized=252*(cs[end]-cs[origin])/sessions
        regime=np.searchsorted(cut,models['rolling60'][origin-1])
        losses={}
        for name,var in models.items():
            forecast=var[origin-1]
            assert np.all(np.isfinite(forecast)&(forecast>0))
            losses[name]=np.log(forecast)+realized/forecast
        block=min(len(origin),ceil(2*252*days/365))
        for name,var in models.items():
            forecast=var[origin-1]; vol_error=np.sqrt(forecast)-np.sqrt(realized)
            interval=paired_interval(losses[name]-losses['fixed'],block)
            for drift in (MU,0.):
                sc=scores(actual,initial,drift,forecast*time,time)
                row=dict(horizon_calendar_days=days,model=name,mu=drift,n=len(origin),
                    min_sessions=int(sessions.min()),max_sessions=int(sessions.max()),
                    vol_mae=np.abs(vol_error).mean(),vol_rmse=np.sqrt(np.mean(vol_error**2)),vol_bias=vol_error.mean(),
                    qlike=losses[name].mean(),qlike_difference_vs_fixed=np.mean(losses[name]-losses['fixed']),
                    paired_qlike_low=interval[0],paired_qlike_high=interval[1],block_length=block,rough_blocks=len(origin)/block)
                row.update({k:float(np.mean(v)) for k,v in sc.items() if k!='pit'})
                rows.append(row)
                if days==30 and drift==MU:
                    details[name]=(origin,end,forecast,realized,sc,regime)
                if drift==MU:
                    for i,o in enumerate(origin):
                        ledger.append(dict(model=name,horizon=days,origin=str(dates[o]),target=str(dates[end[i]]),
                            sessions=int(sessions[i]),calendar_days=int((dates[end[i]]-dates[o]).astype(int)),
                            initial=initial[i],actual=actual[i],variance=forecast[i],realized=realized[i],pit=sc['pit'][i]))
    write(CHAPTER/'volatility_comparison.csv',rows)
    local=Path('data/phase04b'); local.mkdir(parents=True,exist_ok=True)
    write(local/'historical_forecasts.csv',ledger)
    regime_rows=[]
    for name,(_,_,forecast,realized,sc,regime) in details.items():
        for k,label in enumerate(('low','middle','high')):
            keep=regime==k
            regime_rows.append(dict(model=name,regime=label,n=int(keep.sum()),
                vol_mae=np.mean(np.abs(np.sqrt(forecast[keep])-np.sqrt(realized[keep]))),
                qlike=np.mean(np.log(forecast[keep])+realized[keep]/forecast[keep]),coverage95=np.mean(sc['coverage95'][keep])))
    write(CHAPTER/'phase_04b_regimes.csv',regime_rows)
    fig,ax=plt.subplots(figsize=(11,4),layout='constrained')
    for name,var in models.items():
        ax.plot(rd,100*np.sqrt(var),label=name,lw=.8)
    ax.axvline(np.datetime64('2024-01-01'),c='black',ls='--',label='Evaluation begins')
    ax.set(xlabel='Session date (2015–2025)',ylabel='Annualized volatility (%)',title='AAPL adjusted-close volatility; estimates available at close')
    ax.legend(ncol=3); save(fig,'historical_volatility')
    z=(train-train.mean())/train.std(ddof=1)
    acf=lambda r: np.array([np.corrcoef(r[:-h],r[h:])[0,1] for h in range(1,31)])
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout='constrained')
    x=np.linspace(-5,5,200)
    axes[0].hist(z,bins=65,density=True,label='AAPL 2015–2023')
    axes[0].plot(x,np.exp(-x*x/2)/np.sqrt(2*np.pi),label='Normal'); axes[0].legend()
    axes[0].set(xlabel='Standardized daily log return',ylabel='Density')
    axes[1].plot(ndtri((np.arange(len(z))+.5)/len(z)),np.sort(z),'.',ms=2)
    axes[1].plot(x,x,'--'); axes[1].set(xlabel='Standard normal quantile',ylabel='Observed standardized quantile')
    axes[2].plot(range(1,31),acf(train),label='Return')
    axes[2].plot(range(1,31),acf(train**2),label='Squared return'); axes[2].legend()
    axes[2].set(xlabel='Lag (sessions)',ylabel='Pearson autocorrelation',title='Calibration only; descriptive')
    save(fig,'return_diagnostics')
    primary=[r for r in rows if r['horizon_calendar_days']==30 and r['mu']==MU]
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for name,(_,_,_,_,sc,_) in details.items():
        if name in ('fixed','rolling60','EWMA'):
            axes[0].hist(sc['pit'],bins=np.linspace(0,1,11),density=True,histtype='step',label=name)
    axes[0].axhline(1,c='black',ls=':'); axes[0].legend()
    axes[0].set(xlabel='Probability integral transform',ylabel='Density',title='30-day historical-only holdout')
    names=[r['model'] for r in primary]
    axes[1].bar(names,[r['vol_mae']*100 for r in primary]); axes[1].tick_params(axis='x',rotation=30)
    axes[1].set(ylabel='Volatility MAE (annual percentage points)',title='2024–2025 targets, matched origins')
    save(fig,'forecast_diagnostics')
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for name in ('fixed','rolling60','EWMA'):
        row=next(r for r in primary if r['model']==name)
        axes[0].plot([50,90,95],[100*row['coverage'+str(c)] for c in (50,90,95)],'o-',label=name)
    axes[0].plot([50,95],[50,95],'k:',label='Nominal'); axes[0].legend()
    axes[0].set(xlabel='Nominal coverage (%)',ylabel='Observed coverage (%)',title='Overlapping 30-day holdout forecasts')
    nonfixed=[r for r in primary if r['model']!='fixed']
    point=np.array([r['qlike_difference_vs_fixed'] for r in nonfixed])
    lo=np.array([r['paired_qlike_low'] for r in nonfixed]); hi=np.array([r['paired_qlike_high'] for r in nonfixed])
    axes[1].errorbar(np.arange(len(nonfixed)),point,yerr=[point-lo,hi-point],fmt='o',capsize=4)
    axes[1].axhline(0,c='black',ls=':'); axes[1].set_xticks(np.arange(len(nonfixed)),[r['model'] for r in nonfixed],rotation=25)
    axes[1].set(ylabel='QLIKE difference versus fixed (lower better)',title='Paired 95% moving-block intervals; 42 origins/block')
    save(fig,'coverage_and_uncertainty')
    fig,axes=plt.subplots(2,1,figsize=(11,7),layout='constrained')
    for name,(origin,end,forecast,realized,sc,_) in details.items():
        if name in ('fixed','rolling60','EWMA'):
            axes[0].plot(dates[origin],np.sqrt(forecast)*100,label=name,lw=.8)
    axes[0].plot(dates[origin],np.sqrt(realized)*100,label='Subsequent realized',c='black',lw=.7)
    axes[0].legend(ncol=4); axes[0].set(xlabel='Forecast origin',ylabel='Annualized volatility (%)',title='30-calendar-day horizon; no IV available')
    origin,end,f,_,_,_=details['rolling60']; t=(end-origin)/252; v=f*t
    m=MU*t-v/2
    axes[1].fill_between(dates[end],p[origin]*np.exp(m-ndtri(.975)*np.sqrt(v)),p[origin]*np.exp(m+ndtri(.975)*np.sqrt(v)),alpha=.25,label='Rolling60 95% interval')
    axes[1].plot(dates[end],p[end],c='black',lw=.7,label='Actual adjusted close')
    axes[1].set(xlabel='Forecast target session',ylabel='Adjusted USD (snapshot scale)'); axes[1].legend()
    save(fig,'historical_forecasts')
    # A matched real historical forecast origin, normalized to wealth 1 so that
    # no spot-price ledger is embedded. Scoring above remains analytical.
    selected_origin=int(origin[0]); selected_end=int(end[0]); n=selected_end-selected_origin
    shock=np.random.default_rng(42).standard_normal((n,100000))
    brownian=np.cumsum(shock,axis=0)/np.sqrt(252); clock=np.arange(1,n+1)/252
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained'); mc=[]
    for name in ('fixed','rolling60','EWMA'):
        sigma=np.sqrt(models[name][selected_origin-1])
        paths=np.exp((MU-sigma*sigma/2)*clock[:,None]+sigma*brownian)
        terminal=paths[-1]; truth=np.exp(MU*clock[-1]); variance=truth**2*np.expm1(sigma*sigma*clock[-1]); se=np.sqrt(variance/100000)
        quantiles=distribution(1.,MU,sigma*sigma*clock[-1],clock[-1],ndtri([.025,.5,.975]))
        assert abs(terminal.mean()-truth)<5*se
        assert abs(terminal.var(ddof=1)-variance)<5*np.std((terminal-truth)**2,ddof=1)/np.sqrt(100000)
        assert np.max(np.abs(np.quantile(terminal,[.025,.5,.975])-quantiles))<.003
        mc.append(dict(model=name,origin=str(dates[selected_origin]),target=str(dates[selected_end]),sessions=n,
            annual_sigma=float(sigma),analytic_mean=float(truth),mc_mean=float(terminal.mean()),mean_se=float(se),
            analytic_variance=float(variance),mc_variance=float(terminal.var(ddof=1)),
            analytic_quantiles=quantiles.tolist(),mc_quantiles=np.quantile(terminal,[.025,.5,.975]).tolist()))
        axes[0].plot(np.arange(n+1),np.r_[1.,paths[:,0]],label=name)
        axes[1].hist(terminal,bins=80,density=True,histtype='step',label=name)
    axes[0].set(xlabel='Sessions after origin',ylabel='Wealth per initial dollar',title=f'AAPL historical estimates at {dates[selected_origin]}')
    axes[1].set(xlabel='Terminal wealth per initial dollar',ylabel='Density',title=f'{n} sessions, 100,000 paths; matched shocks, seed 42')
    axes[0].legend(); axes[1].legend(); save(fig,'historical_gbm_comparison')
    stats=dict(n_returns=len(train),annual_vol=float(np.sqrt(fixed)),annual_drift=MU,
        excess_kurtosis=float(np.mean(z**4)/np.mean(z**2)**2-3),return_acf1=float(acf(train)[0]),squared_return_acf1=float(acf(train**2)[0]),
        rolling20_min=float(np.nanmin(np.sqrt(models['rolling20']))),rolling20_max=float(np.nanmax(np.sqrt(models['rolling20']))),
        calibration_regime_cutoffs=np.sqrt(cut).tolist(),monte_carlo_controls=mc,historical_iv_status='blocked: no authorized option history')
    (CHAPTER/'phase_04b_checks.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2)); print('30-day primary:',primary)


if __name__=='__main__':
    main()
