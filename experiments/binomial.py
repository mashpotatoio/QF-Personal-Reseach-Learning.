"""European options. Spot, strike, cash and prices use the same currency per share."""
from math import erf, exp, isfinite, log, sqrt
import numpy as np


def payoff(stock, strike, kind):
    if kind not in ("call","put"):
        raise ValueError("Expected call or put")
    return np.maximum((stock-strike) if kind=="call" else (strike-stock), 0.)


def validate(spot, strike, steps):
    if not isinstance(steps,int) or isinstance(steps,bool) or steps < 1:
        raise ValueError("Steps must be a positive integer")
    if not all(isfinite(x) and x>0 for x in (spot,strike)):
        raise ValueError("Spot and strike must be positive finite numbers")


def tree(spot, strike, up, down, growth, steps, kind):
    """Rows run from all-down to all-up. Cash is the present bank balance."""
    validate(spot,strike,steps)
    if not all(map(isfinite,(down,growth,up))) or not 0 < down < growth < up:
        raise ValueError("Expected 0 < down < growth < up")
    p = (growth-down)/(up-down)
    stock = [spot*down**(i-np.arange(i+1))*up**np.arange(i+1) for i in range(steps+1)]
    value = [None]*(steps+1)
    delta, cash = [None]*steps, [None]*steps
    value[-1] = payoff(stock[-1],strike,kind)
    for i in reversed(range(steps)):
        child = value[i+1]
        value[i] = ((1-p)*child[:-1]+p*child[1:])/growth
        delta[i] = np.diff(child)/np.diff(stock[i+1])
        cash[i] = (child[:-1]-delta[i]*stock[i+1][:-1])/growth
    return stock,value,delta,cash


def crr_price(spot,strike,rate,yield_rate,vol,years,steps,kind,american=False):
    """CRR with continuous dividend yield; no discrete cash-dividend approximation."""
    validate(spot,strike,steps)
    if not all(map(isfinite,(rate,yield_rate,vol,years))) or min(vol,years)<0:
        raise ValueError("Expected finite rates and nonnegative volatility and maturity")
    if years==0 or vol==0:
        if american:
            times = np.linspace(0,years,steps+1)
            return float(np.max(np.exp(-rate*times)*payoff(spot*np.exp((rate-yield_rate)*times),strike,kind)))
        return exp(-rate*years)*payoff(spot*exp((rate-yield_rate)*years),strike,kind)
    dt = years/steps
    jump = vol*sqrt(dt)
    up,down = exp(jump),exp(-jump)
    p = (exp((rate-yield_rate)*dt)-down)/(up-down)
    if not 0 < p < 1:
        raise ValueError("Growth outside tree branches; increase steps")
    value = payoff(spot*np.exp((2*np.arange(steps+1)-steps)*jump),strike,kind)
    discount = exp(-rate*dt)
    for level in reversed(range(steps)):
        value = discount*((1-p)*value[:-1]+p*value[1:])
        if american:
            stock = spot*np.exp((2*np.arange(level+1)-level)*jump)
            value = np.maximum(value,payoff(stock,strike,kind))
    return float(value[0])


def black_scholes(spot,strike,rate,yield_rate,vol,years,kind):
    """Independent benchmark for strictly positive maturity and volatility."""
    if kind not in ("call","put"):
        raise ValueError("Expected call or put")
    sign = 1 if kind=="call" else -1
    width = vol*sqrt(years)
    d1 = (log(spot/strike)+(rate-yield_rate+vol**2/2)*years)/width
    def cdf(x):
        return (1+erf(x/sqrt(2)))/2
    return sign*(spot*exp(-yield_rate*years)*cdf(sign*d1) -
                 strike*exp(-rate*years)*cdf(sign*(d1-width)))


if __name__ == "__main__":
    for steps in (1,2):
        for kind in ("call","put"):
            _,values,delta,cash = tree(100,100,1.2,.9,1.05,steps,kind)
            print(steps,kind,"premium,delta,cash",values[0][0],delta[0][0],cash[0][0])
    for n in (1,2,5,10,25,50,100,200,500,1000):
        print(n,*[crr_price(100,100,.05,0,.2,1,n,k) for k in ("call","put")])
