"""Actual delayed Nasdaq AAPL quotes: test one common BSM volatility.

Raw snapshots and contract-level calculations stay in ignored data/phase04b/.
Run from the Git root. No network requests or historical-IV backfill are made.
"""
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from math import exp, log, sqrt
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import minimize_scalar
from experiments.implied_volatility import bsm, implied_vol
from experiments.binomial import crr_price

CHAPTER=Path('04_GBM_and_Risk_Analysis')
LOCAL=Path('data/phase04b')
FIGURES=CHAPTER/'figures'/'phase_04b_market'
REFERENCE=datetime(2026,12,24,13,tzinfo=timezone(timedelta(hours=-5)))
HISTORICAL_VOL=.29049751720408457


def number(value):
    try:
        result=float(str(value).replace(',','').replace('$',''))
        return result if np.isfinite(result) else None
    except (ValueError,TypeError):
        return None


def rate_curve(years,nodes):
    months=np.asarray(nodes['tenor_months'],float)
    yields=np.asarray(nodes['par_yields_percent'],float)/100
    if np.any(np.diff(months)<=0) or np.any(~np.isfinite(yields)) or years<=0:
        raise ValueError('Invalid curve')
    y=np.interp(years,months/12,yields)
    return float(2*np.log1p(y/2))


def check_input_dates(rates,dividends):
    limit=REFERENCE.date()
    for key in ('date','release_date'):
        if datetime.strptime(rates[key],'%Y-%m-%d').date()>limit:
            raise ValueError('Rate inputs were unavailable at reference date')
    latest=dividends['dividends']['rows'][0]
    if datetime.strptime(latest['declarationDate'],'%m/%d/%Y').date()>limit:
        raise ValueError('Dividend declaration postdates reference date')


def select(raw,rates,spot,dividend,max_spread=.2,min_interest=100):
    rows=[]; rejected=Counter(); expiry=None
    for rawrow in raw['data']['table']['rows']:
        if rawrow['expirygroup']:
            expiry=datetime.strptime(rawrow['expirygroup'],'%B %d, %Y').replace(hour=16,tzinfo=REFERENCE.tzinfo)
            continue
        t=(expiry-REFERENCE).total_seconds()/(365*86400)
        if not 7<=t*365<=100:
            rejected['maturity']+=2;continue
        strike=number(rawrow['strike'])
        if strike is None or strike<=0:
            rejected['strike']+=2;continue
        rate=rate_curve(t,rates); x=log(strike/(spot*exp((rate-dividend)*t)))
        for prefix,kind in [('c','call'),('p','put')]:
            bid,ask,oi=[number(rawrow[prefix+'_'+key]) for key in ('Bid','Ask','Openinterest')]
            if bid is None or ask is None or oi is None:
                rejected['missing_bid_ask_or_OI']+=1;continue
            if bid<=0 or ask<=bid:
                rejected['nonpositive_or_crossed_or_zero_width']+=1;continue
            mid=(bid+ask)/2
            if oi<min_interest:
                rejected['open_interest']+=1;continue
            if (ask-bid)/mid>max_spread:
                rejected['relative_spread']+=1;continue
            if abs(x)>.2:
                rejected['moneyness']+=1;continue
            try:
                inversion=implied_vol(mid,spot,strike,rate,dividend,t,kind)
            except ValueError:
                rejected['midpoint_not_identifiable_European_IV']+=1;continue
            intervals=[]
            for price in (bid,ask):
                try: intervals.append(implied_vol(price,spot,strike,rate,dividend,t,kind).volatility)
                except ValueError: intervals.append(None)
            rows.append(dict(id=f'{expiry.date()}-{strike:g}-{kind}',expiry=str(expiry.date()),kind=kind,
                strike=strike,spot=spot,rate=rate,dividend=dividend,t=t,x=x,bid=bid,ask=ask,mid=mid,
                oi=oi,volume=number(rawrow[prefix+'_Volume']),last=number(rawrow[prefix+'_Last']),
                iv=inversion.volatility,iv_bid=intervals[0],iv_ask=intervals[1],low_vega=inversion.low_vega,
                calibration=False))
    return rows,dict(rejected)


def split(rows):
    """Near-ATM calls alternate by strike separately in each maturity."""
    rows=[dict(r,calibration=False) for r in rows]
    for expiry in sorted({r['expiry'] for r in rows}):
        near=sorted([r for r in rows if r['kind']=='call' and r['expiry']==expiry and abs(r['x'])<=.05],key=lambda r:r['strike'])
        if len(near)<2: continue
        for r in near[::2]: r['calibration']=True
    if sum(r['calibration'] for r in rows)<2:
        raise ValueError('Insufficient disjoint near-ATM calibration sample')
    return rows


def fit(rows):
    calibration=[r for r in rows if r['calibration']]
    if not calibration: raise ValueError('Empty calibration subset')
    def objective(vol):
        return np.mean([(bsm(r['spot'],r['strike'],r['rate'],r['dividend'],vol,r['t'],r['kind'])-r['mid'])**2 for r in calibration])
    fitted=minimize_scalar(objective,bounds=(.001,3),method='bounded',options={'xatol':1e-10})
    if not fitted.success or not .0011<fitted.x<2.9999: raise ValueError('Common volatility optimum failed/intersects search boundary')
    return float(fitted.x)


def metrics(rows,prices):
    if not rows: raise ValueError('Empty validation subset')
    mid=np.array([r['mid'] for r in rows]); bid=np.array([r['bid'] for r in rows]);ask=np.array([r['ask'] for r in rows])
    prices=np.asarray(prices);error=prices-mid
    return dict(n=len(rows),mae=float(np.mean(abs(error))),rmse=float(np.sqrt(np.mean(error**2))),
        absolute_error_full_spreads=float(np.mean(abs(error)/(ask-bid))),within_spread=float(np.mean((prices>=bid)&(prices<=ask))))


def intersection(rows):
    usable=[r for r in rows if r['iv_bid'] is not None and r['iv_ask'] is not None]
    if not usable: return dict(n=0,lower=None,upper=None,compatible=None)
    lower=max(r['iv_bid'] for r in usable);upper=min(r['iv_ask'] for r in usable)
    return dict(n=len(usable),lower=lower,upper=upper,compatible=lower<=upper)


def price(row,vol,american=False,steps=800):
    args=(row['spot'],row['strike'],row['rate'],row['dividend'],vol,row['t'])
    return crr_price(*args,steps,row['kind'],american=True) if american else bsm(*args,row['kind'])


def sensitivity(rows,name,spot_factor=1.,rate_shift=0.,dividend_factor=1.,time_shift=0.):
    """Freeze contract membership and calibration labels while changing inputs."""
    changed=[]
    for r in rows:
        q=dict(r,spot=r['spot']*spot_factor,rate=r['rate']+rate_shift,dividend=r['dividend']*dividend_factor,t=r['t']+time_shift/365)
        for field,price_field in [('iv_bid','bid'),('iv_ask','ask')]:
            try:q[field]=implied_vol(q[price_field],q['spot'],q['strike'],q['rate'],q['dividend'],q['t'],q['kind']).volatility
            except ValueError:q[field]=None
        changed.append(q)
    vol=fit(changed);validation=[r for r in changed if not r['calibration'] and r['kind']=='call']
    return dict(scenario=name,common_vol=vol,**metrics(validation,[price(r,vol) for r in validation]),
        **{'intersection_'+k:v for k,v in intersection(validation).items()})


def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def save(fig,name):
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig.savefig(FIGURES/(name+'.png'),dpi=180,bbox_inches='tight');plt.close(fig)


def main():
    manifest=json.loads((LOCAL/'cross_section_manifest.json').read_text())
    for entry in manifest:
        if hashlib.sha256((LOCAL/entry['file']).read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError('Input checksum mismatch')
    raw=json.loads((LOCAL/'nasdaq-cross-section.json').read_text())
    spot=float(re.search(r'\$([\d.]+)',raw['data']['lastTrade']).group(1))
    if 'DEC 24, 2026' not in raw['data']['lastTrade']:raise ValueError('Snapshot date changed; new protocol required')
    dividend_raw=json.loads((LOCAL/'nasdaq-dividends.json').read_text())['data']
    cash=float(dividend_raw['dividends']['rows'][0]['amount'].replace('$',''))
    rates=json.loads((LOCAL/'cross_section_rates.json').read_text())
    check_input_dates(rates,dividend_raw)
    selected,rejected=select(raw,rates,spot,4*cash/spot);rows=split(selected);common=fit(rows)
    terms={e:fit([r for r in rows if r['expiry']==e]) for e in sorted({r['expiry'] for r in rows if r['calibration']})}
    output=[]
    for kind in ('call','put'):
        validation=[r for r in rows if not r['calibration'] and r['kind']==kind and r['expiry'] in terms]
        for model in ('Historical reference BSM','Common volatility BSM','Maturity-specific BSM','Common volatility American CRR'):
            prices=[price(r,HISTORICAL_VOL if model.startswith('Historical') else terms[r['expiry']] if model.startswith('Maturity') else common,american='American' in model) for r in validation]
            output.append(dict(evidence='Actual Nasdaq delayed quotes; timestamps unavailable',kind=kind,model=model,
                fitted_vol=common if 'Common' in model else HISTORICAL_VOL if model.startswith('Historical') else '',**metrics(validation,prices)))
    write_csv(CHAPTER/'option_pricing_metrics.csv',output)
    validations=[r for r in rows if not r['calibration'] and r['kind']=='call' and r['expiry'] in terms]
    term_summary=[]
    for e in terms:
        sample=[r for r in validations if r['expiry']==e]
        term_summary.append(dict(expiry=e,calibration_n=sum(r['calibration'] and r['expiry']==e for r in rows),
            validation_n=len(sample),fitted_vol=terms[e],**{'intersection_'+k:v for k,v in intersection(sample).items()}))
    write_csv(CHAPTER/'option_maturity_metrics.csv',term_summary)
    sensitivities=[sensitivity(rows,'base'),sensitivity(rows,'spot -0.5%',spot_factor=.995),sensitivity(rows,'spot +0.5%',spot_factor=1.005),
        sensitivity(rows,'rate -100bp',rate_shift=-.01),sensitivity(rows,'rate +100bp',rate_shift=.01),
        sensitivity(rows,'zero dividend',dividend_factor=0),sensitivity(rows,'double dividend',dividend_factor=2),
        sensitivity(rows,'valuation one day earlier',time_shift=1)]
    for spread,interest in [(.1,100),(.3,100),(.2,50),(.2,200)]:
        variant,_=select(raw,rates,spot,4*cash/spot,spread,interest)
        variant=split(variant)
        sensitivities.append(sensitivity(variant,f'spread<={spread:g}; OI>={interest}'))
    write_csv(CHAPTER/'option_quote_sensitivity.csv',sensitivities)
    write_csv(LOCAL/'option_contract_ledger.csv',rows)
    convergence=[]
    for kind in ('call','put'):
        sample=[r for r in rows if r['kind']==kind and not r['calibration']]
        differences=[abs(price(r,common,True,400)-price(r,common,True,800)) for r in sample]
        convergence.append(dict(kind=kind,n=len(sample),mean_absolute_400_800_difference=float(np.mean(differences)),max_absolute_400_800_difference=float(np.max(differences))))
    summary=dict(source='Nasdaq public delayed option-chain endpoint',underlying_reference=raw['data']['lastTrade'],
        reference_valuation_time=REFERENCE.isoformat(),actual_quote_timestamps_available=False,raw_returned_rows=raw['data']['totalRecord'],
        raw_strike_maturity_rows=sum(not r['expirygroup'] for r in raw['data']['table']['rows']),
        selected_calls=sum(r['kind']=='call' for r in rows),selected_puts=sum(r['kind']=='put' for r in rows),
        calibration_calls=sum(r['calibration'] for r in rows),validation_calls=len(validations),
        common_volatility=common,call_iv_min=min(r['iv'] for r in rows if r['kind']=='call'),call_iv_max=max(r['iv'] for r in rows if r['kind']=='call'),
        calls_low_vega=sum(r['low_vega'] for r in rows if r['kind']=='call'),call_validation_intersection=intersection(validations),
        exclusions=rejected,rate_inputs=rates,quarterly_dividend=cash,continuous_dividend_yield=4*cash/spot,
        convergence=convergence,provenance=manifest,
        conclusion='Exploratory quote-consistency test only; missing timestamps prevent a synchronized market rejection.')
    (CHAPTER/'option_cross_section_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    calls=[r for r in rows if r['kind']=='call']; expiries=sorted({r['expiry'] for r in calls})
    fig,axes=plt.subplots(3,3,figsize=(13,10),layout='constrained')
    for ax,e in zip(axes.flat,expiries):
        sample=sorted([r for r in calls if r['expiry']==e],key=lambda r:r['x'])
        ax.scatter([r['x'] for r in sample],[100*r['iv'] for r in sample],s=12,label='Midpoint IV')
        valid=[r for r in sample if r['iv_bid'] is not None and r['iv_ask'] is not None]
        ax.vlines([r['x'] for r in valid],[100*r['iv_bid'] for r in valid],[100*r['iv_ask'] for r in valid],lw=.7,alpha=.5)
        ax.axhline(100*common,c='black',ls='--',label='Common sigma')
        ax.set(title=e,xlabel='ln(K/F)',ylabel='European IV (%)');ax.legend(fontsize=6)
    for ax in list(axes.flat)[len(expiries):]:ax.set_visible(False)
    fig.suptitle('AAPL actual delayed quotes, stock reference 2026-12-24; quote times unknown\nVertical lines: bid–ask IV; each panel uses one expiry')
    save(fig,'market_iv_smiles')
    atm=[]
    for e in expiries:
        sample=sorted([r for r in calls if r['expiry']==e],key=lambda r:r['x'])
        x=[r['x'] for r in sample];t=sample[0]['t']
        if min(x)<=0<=max(x):
            atm.append((t,float(sqrt(np.interp(0,x,[r['iv']**2*t for r in sample])/t))))
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    axes[0].plot([t*365 for t,v in atm],[100*v for t,v in atm],'o-',label='Strike-interpolated ATM IV')
    axes[0].axhline(100*common,c='black',ls='--',label='Common sigma');axes[0].legend()
    axes[0].set(xlabel='ACT/365 maturity (calendar days)',ylabel='IV (%)',title='Actual-quote ATM term structure')
    for e in expiries:
        sample=[r for r in validations if r['expiry']==e]
        axes[1].scatter([r['x'] for r in sample],[(price(r,common)-r['mid'])/(r['ask']-r['bid']) for r in sample],s=10,label=e)
    axes[1].axhspan(-.5,.5,color='grey',alpha=.2,label='Within bid–ask')
    axes[1].set(xlabel='ln(K/F)',ylabel='(BSM price − midpoint) / full spread',title='Disjoint validation calls; one common sigma')
    axes[1].legend(fontsize=6,ncol=2);save(fig,'market_term_and_residuals')
    fig=plt.figure(figsize=(10,6),layout='constrained');ax=fig.add_subplot(projection='3d')
    x=np.array([r['x'] for r in calls]);t=np.array([365*r['t'] for r in calls]);iv=np.array([100*r['iv'] for r in calls])
    ax.plot_trisurf(x,t,iv,alpha=.18,color='grey');ax.scatter(x,t,iv,c=iv,cmap='viridis',s=10)
    ax.set(xlabel='ln(K/F)',ylabel='Calendar days',zlabel='European IV (%)',title='AAPL actual quote IV points; translucent mesh is interpolation\nStock date 2026-12-24, contract quote times unknown')
    save(fig,'market_iv_surface')
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    axes[0].scatter([r['mid'] for r in validations],[price(r,common) for r in validations],s=12)
    extent=max(r['mid'] for r in validations);axes[0].plot([0,extent],[0,extent],'k--')
    axes[0].set(xlabel='Observed bid–ask midpoint (USD)',ylabel='Common-vol BSM price (USD)',title='Disjoint actual-quote validation calls')
    for e in expiries:
        sample=[r for r in validations if r['expiry']==e]
        axes[1].scatter([r['strike'] for r in sample],[price(r,common)-r['mid'] for r in sample],s=12,label=e)
    axes[1].axhline(0,c='black',ls=':');axes[1].legend(fontsize=6,ncol=2)
    axes[1].set(xlabel='Strike (USD)',ylabel='Model minus midpoint (USD)',title='Residual pattern across strikes and maturities')
    save(fig,'market_prices_and_errors')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('provenance','rate_inputs')},indent=2));print(output)


if __name__=='__main__':main()
