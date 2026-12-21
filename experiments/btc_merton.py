"""Phase 06B deterministic physical-measure calibration."""
import json
from datetime import timedelta
from itertools import product

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln, logsumexp, ndtr
from scipy.stats import norm

from experiments.btc_daily import START, load
from experiments.merton import CHAPTER

N = np.arange(17)
BOUNDS = np.array([[-10, 10], [.02, 3], [.01, 365], [-.5, .5], [.001, .6]])
SCALE = np.array([5, .5, 100, .05, .05])
STARTS = [[0, .4, rate, j, .06] for rate, j in product((5, 60, 200), (-.03, .03))]


def components(p):
    a, sigma, rate, j, d = p
    logw = -rate/365 + N*np.log(rate/365) - gammaln(N+1)
    return logw, a/365 + N*j, sigma**2/365 + N*d**2


def likelihood(p, x):
    logw, mean, var = components(p)
    residual = x[:, None] - mean
    terms = logw - .5*(np.log(2*np.pi*var) + residual**2/var)
    total = logsumexp(terms, axis=1)
    return total, np.exp(terms-total[:, None]), residual, var


def objective(z, x):
    p = z*SCALE
    total, posterior, residual, var = likelihood(p, x)
    dm = (posterior*residual/var).sum(axis=0)
    dv = (.5*posterior*((residual/var)**2 - 1/var)).sum(axis=0)
    gradient = [dm.sum()/365, 2*p[1]*dv.sum()/365,
                posterior.sum(axis=0) @ (N/p[2]-1/365), dm @ N, 2*p[4]*(dv @ N)]
    return -total.sum(), -SCALE*gradient


def fit(x, starts, fixed=None):
    bounds = BOUNDS/SCALE[:, None]
    if fixed is not None:
        bounds[2] = fixed/SCALE[2]
    runs = []
    for start in starts:
        result = minimize(objective, start/SCALE, args=(x,), method="L-BFGS-B",
                          jac=True, bounds=bounds, options={"ftol": 1e-13, "maxiter": 500})
        p = result.x*SCALE
        distance = np.min(abs(BOUNDS-p[:, None]), axis=1)/np.ptp(BOUNDS, axis=1)
        runs.append(dict(parameters=p.tolist(), logL=float(-result.fun),
                         converged=bool(result.success), iterations=int(result.nit),
                         limits=[name for name, r in zip("a sigma lambda j d".split(), distance)
                                 if r <= .001 and not (fixed and name == "lambda")]))
    best = max((r for r in runs if r["converged"]), key=lambda r: r["logL"])
    return best, runs


def cdf(x, p):
    w, m, v = components(p)
    return ndtr((x[:, None]-m)/np.sqrt(v)) @ np.exp(w)


def main():
    x, source = load()
    best, runs = fit(x, STARTS)
    p = best["parameters"]
    profile = []
    for rate in (1, 5, 10, 25, 50, 75, 100, 125, 150, 175, 200, 250, 300, 365):
        point, _ = fit(x, [p, *STARTS[:2]], rate)
        profile.append(point)
        if point["logL"] > best["logL"] + 1e-5:
            raise ValueError("Profile exceeds unrestricted fit")
    gaussian = norm(x.mean(), x.std())
    pit = {"Gaussian": gaussian.cdf(x), "Merton": cdf(x, p)}
    posterior = likelihood(p, x)[1]
    extremes = [{"date": str(START+timedelta(days=int(i)+1)),
                 "p_jump": float(posterior[i, 1:].sum().clip(0, 1))}
                for i in np.argsort(-abs(x))[:10]]
    report = dict(returns=len(x), gaussian=dict(mean=x.mean(), sd=x.std(),
                  logL=gaussian.logpdf(x).sum()), merton=best, runs=runs, profile=profile,
                  extremes=extremes, tails={k: [int(sum(u < .01)), int(sum(u > .99))]
                                            for k, u in pit.items()})
    for name, obj in [("btc_fit", report), ("btc_sources", source)]:
        (CHAPTER/f"{name}.json").write_text(json.dumps(obj, indent=2, allow_nan=False)+"\n")
    print(best, report["gaussian"], report["tails"], extremes)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    axes[0].plot([r["parameters"][2] for r in profile],
                 [r["logL"]-best["logL"] for r in profile], ".-")
    axes[0].scatter(p[2], 0, color="black")
    axes[0].set(title="Intensity profile", xlabel="Jumps per year", ylabel="Log likelihood minus peak")
    grid = np.geomspace(.001, .1, 60)
    for model, u in pit.items():
        axes[1].hist(u, bins=np.linspace(0, 1, 21), density=True, histtype="step", label=model)
        for side, values, style in [("lower", u, "-"), ("upper", 1-u, "--")]:
            axes[2].plot(grid*100, [100*np.mean(values<t) for t in grid], style,
                         color="C0" if model == "Gaussian" else "C1", label=f"{model} {side}")
    axes[1].axhline(1, color="gray", ls=":")
    axes[1].set(title="Probability integral transform", xlabel="Fitted CDF", ylabel="Density")
    axes[2].plot(grid*100, grid*100, "k:")
    axes[2].set(title="Daily tail frequencies", xlabel="Nominal (%)", ylabel="Observed (%)", xscale="log")
    for ax in axes[1:]:
        ax.legend(fontsize=8)
    fig.savefig(CHAPTER/"figures/btc_calibration.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
