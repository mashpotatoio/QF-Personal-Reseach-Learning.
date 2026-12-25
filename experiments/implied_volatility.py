"""European BSM inversion and horizon matching. Inputs are per-share currency, ACT/365 years."""
from dataclasses import dataclass
from math import exp, isfinite, log, sqrt
import numpy as np
from scipy.special import ndtr
from scipy.optimize import brentq
from experiments.binomial import validate, crr_price


def bounds(spot, strike, rate, dividend, years, kind):
    validate(spot,strike,1)
    if kind not in ('call','put') or not all(map(isfinite,(rate,dividend,years))) or years<0:
        raise ValueError('Invalid option inputs')
    s,k=spot*exp(-dividend*years),strike*exp(-rate*years)
    return (max(s-k,0.),s) if kind=='call' else (max(k-s,0.),k)


def bsm(spot,strike,rate,dividend,vol,years,kind='call'):
    lower,_=bounds(spot,strike,rate,dividend,years,kind)
    if not isfinite(vol) or vol<0:
        raise ValueError('Invalid volatility')
    if vol==0 or years==0:
        return lower
    width=vol*sqrt(years)
    d1=(log(spot/strike)+(rate-dividend)*years)/width+width/2
    d2=d1-width
    s,k=spot*exp(-dividend*years),strike*exp(-rate*years)
    # Evaluate the OTM leg directly, then parity, reducing cancellation in deep ITM.
    if s<=k:
        call=s*ndtr(d1)-k*ndtr(d2)
        put=call+k-s
    else:
        put=k*ndtr(-d2)-s*ndtr(-d1)
        call=put+s-k
    return float(call if kind=='call' else put)


def vega(spot,strike,rate,dividend,vol,years):
    bounds(spot,strike,rate,dividend,years,'call')
    if not isfinite(vol) or vol<=0 or years<=0:
        raise ValueError('Vega needs positive volatility and maturity')
    d1=(log(spot/strike)+(rate-dividend+vol*vol/2)*years)/(vol*sqrt(years))
    return spot*exp(-dividend*years)*exp(-d1*d1/2)/sqrt(2*np.pi)*sqrt(years)


@dataclass(frozen=True)
class IVResult:
    volatility: float
    vega: float
    low_vega: bool
    price_error: float


def implied_vol(price,spot,strike,rate,dividend,years,kind='call',max_vol=8.,price_tol=1e-9):
    """Finite interior IV only. Boundary prices are unidentifiable; never clip invalid prices."""
    low,high=bounds(spot,strike,rate,dividend,years,kind)
    if not all(map(isfinite,(price,max_vol,price_tol))) or max_vol<=0 or price_tol<=0:
        raise ValueError('Invalid solver controls')
    if years<=0 or not low+price_tol<price<high-price_tol:
        raise ValueError('Price outside identifiable European bounds')
    def residual(vol):
        return bsm(spot,strike,rate,dividend,vol,years,kind)-price
    upper=min(.5,max_vol)
    while residual(upper)<0 and upper<max_vol:
        upper=min(2*upper,max_vol)
    if residual(upper)<0:
        raise ValueError('IV bracket failed')
    vol=brentq(residual,0.,upper,xtol=1e-13,rtol=1e-13)
    sensitivity=vega(spot,strike,rate,dividend,vol,years)
    return IVResult(vol,sensitivity,sensitivity<.01*spot, residual(vol))


def american_iv(price,spot,strike,rate,dividend,years,kind='call',steps=800):
    """Synthetic sensitivity only; finite tree steps introduce inversion error."""
    validate(spot,strike,steps)
    bounds(spot,strike,rate,dividend,years,kind)
    if years<=0 or not isfinite(price):
        raise ValueError('Invalid American inversion inputs')
    # CRR risk-neutral probability requires sufficiently wide branches.
    floor=max(1e-4,abs(rate-dividend)*sqrt(years/steps)*1.01)
    def residual(vol):
        return crr_price(spot,strike,rate,dividend,vol,years,steps,kind,american=True)-price
    if residual(floor)>=0 or residual(4.)<=0:
        raise ValueError('American IV bracket failed')
    return brentq(residual,floor,4.,xtol=1e-10)


def total_variance_iv(maturities,vols,target):
    t,s=np.asarray(maturities,float),np.asarray(vols,float)
    if t.ndim!=1 or s.shape!=t.shape or len(t)<1 or not np.all(np.isfinite(t)&np.isfinite(s)):
        raise ValueError('Invalid term structure')
    if np.any(t<=0) or np.any(s<=0) or np.any(np.diff(t)<=0) or not isfinite(target) or not t[0]<=target<=t[-1]:
        raise ValueError('Unbracketed horizon or unordered maturities')
    return float(sqrt(np.interp(target,t,s*s*t)/target))


def quote_mid(bid,ask,open_interest,age_seconds,sync_seconds,max_spread=.2):
    """Normalized quote eligibility; timezone/deliverable validation belongs to ingestion."""
    if not all(map(isfinite,(bid,ask,open_interest,age_seconds,sync_seconds,max_spread))):
        raise ValueError('Missing quote field')
    if bid<=0 or ask<bid or open_interest<100 or not 0<=age_seconds<=60 or not 0<=sync_seconds<=60 or max_spread<=0:
        raise ValueError('Ineligible quote')
    mid=(bid+ask)/2
    if (ask-bid)/mid>max_spread:
        raise ValueError('Spread too wide')
    return mid
