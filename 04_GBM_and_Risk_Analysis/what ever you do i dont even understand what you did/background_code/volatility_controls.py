"""Synthetic teaching controls, never AAPL market observations."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import json
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize_scalar
from scipy.special import ndtri
from experiments.apple_gbm import write
CHAPTER = Path(__file__).resolve().parents[1]
from apple_volatility import save, distribution, MU
from experiments.implied_volatility import bsm, implied_vol, total_variance_iv, american_iv
from experiments.binomial import crr_price


def main():
    # An invented nonflat surface deliberately violates constant volatility.
    spot,rate,q=100.,.04,.01
    strikes=np.arange(80.,121.,5.)
    maturities=np.array([14,30,60,90])/365
    contracts=[]
    for t in maturities:
        forward=spot*np.exp((rate-q)*t)
        for i,k in enumerate(strikes):
            x=np.log(k/forward)
            vol=.24-.25*x+.6*x*x+.04*np.sqrt(t)
            mid=bsm(spot,k,rate,q,vol,t)
            recovered=implied_vol(mid,spot,k,rate,q,t).volatility
            contracts.append(dict(t=t,strike=k,x=x,mid=mid,iv=recovered,
                bid=max(0,mid-.05),ask=mid+.05,calibrate=abs(x)<=.05 and i%2==0))
    calibration=[r for r in contracts if r['calibrate']]
    validation=[r for r in contracts if not r['calibrate']]
    objective=lambda vol: np.mean([(bsm(spot,r['strike'],rate,q,vol,r['t'])-r['mid'])**2 for r in calibration])
    fitted=minimize_scalar(objective,bounds=(.01,1),method='bounded').x
    rows=[]
    for name,vol,american in [('Historical reference',.29049751720408457,False),('Common BSM fit',fitted,False),('Common American CRR',fitted,True)]:
        prices=np.array([crr_price(spot,r['strike'],rate,q,vol,r['t'],800,'call',american=True) if american else bsm(spot,r['strike'],rate,q,vol,r['t']) for r in validation])
        mid=np.array([r['mid'] for r in validation]); spread=np.array([r['ask']-r['bid'] for r in validation])
        errors=prices-mid
        rows.append(dict(evidence='SYNTHETIC European-generated calls',model=name,n_validation=len(mid),vol=float(vol),
            mae=float(np.mean(abs(errors))),rmse=float(np.sqrt(np.mean(errors**2))),
            mae_full_spread_units=float(np.mean(abs(errors)/spread)),within_spread=float(np.mean((prices>=np.array([r['bid'] for r in validation]))&(prices<=np.array([r['ask'] for r in validation]))))))
    write(CHAPTER/'phase_04b_synthetic_pricing.csv',rows)
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
    atm=[]
    for t in maturities:
        subset=[r for r in contracts if r['t']==t]
        x=np.array([r['x'] for r in subset]); iv=np.array([r['iv'] for r in subset])
        atm.append(np.sqrt(np.interp(0,x,iv**2*t)/t))
        axes[0,0].plot(x,iv*100,'o-',label=f'{t*365:.0f} days')
        errors=[bsm(spot,r['strike'],rate,q,fitted,t)-r['mid'] for r in subset]
        axes[1,0].plot(x,errors,'o-',label=f'{t*365:.0f} days')
    axes[0,0].legend(); axes[0,0].set(xlabel='Forward log-moneyness ln(K/F)',ylabel='Implied volatility (%)',title='SYNTHETIC smile; dots are invented contracts')
    axes[1,0].axhline(0,c='black',ls=':'); axes[1,0].set(xlabel='Forward log-moneyness',ylabel='Common-fit minus synthetic midpoint (USD)',title='Includes calibration and validation points')
    grid=np.linspace(maturities[0],maturities[-1],100)
    axes[0,1].plot(grid*365,[100*total_variance_iv(maturities,atm,t) for t in grid],label='Total-variance interpolation')
    axes[0,1].scatter(maturities*365,np.array(atm)*100,label='Strike-interpolated ATM'); axes[0,1].legend()
    axes[0,1].set(xlabel='ACT/365 maturity (calendar days)',ylabel='ATM IV (%)',title='SYNTHETIC term structure; no extrapolation')
    axes[1,1].scatter([r['mid'] for r in validation],[bsm(spot,r['strike'],rate,q,fitted,r['t']) for r in validation],label='Disjoint validation')
    axes[1,1].plot([0,23],[0,23],'--',c='black'); axes[1,1].legend()
    axes[1,1].set(xlabel='Synthetic midpoint (USD)',ylabel='Common-fit BSM (USD)',title='Not observed market prices')
    save(fig,'synthetic_options')
    fig=plt.figure(figsize=(9,5),layout='constrained'); ax=fig.add_subplot(projection='3d')
    # A connected mesh between invented points, not additional observations.
    xx=np.array([r['x'] for r in contracts]).reshape(len(maturities),-1)
    tt=np.broadcast_to(maturities[:,None]*365,xx.shape)
    vv=np.array([r['iv'] for r in contracts]).reshape(xx.shape)*100
    ax.plot_wireframe(xx,tt,vv,color='grey',alpha=.5)
    ax.scatter(xx,tt,vv,c=vv,cmap='viridis')
    ax.set(xlabel='ln(K/F)',ylabel='Calendar days',zlabel='IV (%)',title='SYNTHETIC IV surface: dots invented, mesh visual interpolation')
    save(fig,'synthetic_surface')
    # Coupled exact daily paths. These sigma choices are assumptions, not fitted AAPL IV.
    rng=np.random.default_rng(42); z=rng.standard_normal((21,100000)); w=np.cumsum(z,axis=0)/np.sqrt(252)
    t=np.arange(1,22)/252
    vols={'Historical reference':.29049751720408457,'Illustrative lower volatility':.20,'Illustrative higher volatility':.40}
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained'); checks=[]
    for name,sigma in vols.items():
        paths=100*np.exp((MU-sigma*sigma/2)*t[:,None]+sigma*w)
        terminal=paths[-1]; expected=100*np.exp(MU*t[-1]); var=expected**2*np.expm1(sigma*sigma*t[-1]); se=np.sqrt(var/len(terminal))
        assert abs(terminal.mean()-expected)<5*se
        quantiles=distribution(100,MU,sigma*sigma*t[-1],t[-1],ndtri([.025,.5,.975]))
        assert abs(terminal.var(ddof=1)-var)<5*np.std((terminal-expected)**2,ddof=1)/np.sqrt(len(terminal))
        np.testing.assert_allclose(np.quantile(terminal,[.025,.5,.975]),quantiles,rtol=.003)
        checks.append(dict(model=name,sigma=sigma,analytic_mean=expected,mc_mean=terminal.mean(),mean_se=se,
            analytic_variance=var,mc_variance=terminal.var(ddof=1),analytic_quantiles=quantiles.tolist(),mc_quantiles=np.quantile(terminal,[.025,.5,.975]).tolist()))
        axes[0].plot(np.r_[0,t]*252,np.r_[100,paths[:,0]],label=name)
        axes[1].hist(terminal,bins=90,density=True,histtype='step',label=name)
    axes[0].legend(fontsize=8); axes[1].legend(fontsize=8)
    axes[0].set(xlabel='Sessions',ylabel='Hypothetical stock price (USD)',title='Shared shocks, one illustrative path per sigma')
    axes[1].set(xlabel='Terminal price (USD)',ylabel='Density',title='SYNTHETIC 21-session, 100,000 paths; seed 42')
    save(fig,'synthetic_gbm')
    # Deep ITM put: exercise premium changes the European-inverted coordinate.
    american=crr_price(100,120,.04,.01,.25,.5,800,'put',american=True)
    european=bsm(100,120,.04,.01,.25,.5,'put')
    sensitivity=dict(american_put_price=american,european_put_price=european,
        european_iv_of_american_price=implied_vol(american,100,120,.04,.01,.5,'put').volatility,
        american_iv=american_iv(american,100,120,.04,.01,.5,'put'),steps=800,dividend_assumption='continuous 1% yield, no dated cash dividends')
    (CHAPTER/'phase_04b_synthetic_checks.json').write_text(json.dumps(dict(common_vol=float(fitted),n_calibration=len(calibration),n_validation=len(validation),gbm=checks,american=sensitivity),indent=2)+'\n')
    print(rows); print(sensitivity)


if __name__=='__main__':
    main()
