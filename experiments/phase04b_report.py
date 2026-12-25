"""Build Phase 04B teaching notebooks from completed aggregate evidence.

Execute new code cells in order in a fresh Python process (this module's process).
This is not a Jupyter/Colab kernel execution or hosted compatibility certification.
"""
import base64
import contextlib
import csv
import io
import json
from pathlib import Path
from experiments.apple_gbm import CHAPTER


def md(text):
    return dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),outputs=[],execution_count=None)


def figure(name,text):
    cell=md(f'### {name.replace("_"," ").capitalize()}\n\n![{name}](attachment:{name}.png)\n\n{text}')
    raw=(CHAPTER/'figures'/'phase_04b'/(name+'.png')).read_bytes()
    cell['attachments']={name+'.png':{'image/png':base64.b64encode(raw).decode()}}
    return cell


SETUP='''from pathlib import Path
import os, sys, json, csv, importlib.util, subprocess
candidates = [Path.cwd(), *Path.cwd().parents, Path.cwd() / 'quant-learning']
root = next((p for p in candidates if (p / 'experiments/apple_volatility.py').exists()), None)
if root is None:
    raise RuntimeError('Open this notebook inside the cloned repository; see setup instructions above.')
os.chdir(root)
if str(root) not in sys.path:
    sys.path.insert(0, str(root))
if any(importlib.util.find_spec(p) is None for p in ('numpy', 'scipy', 'matplotlib')):
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
chapter = root / '04_GBM_and_Risk_Analysis'
print('Repository located; dependencies available. No network market-data request is made.')'''


def notebook(cells,path):
    namespace={'__name__':'__phase04b_notebook__'}
    count=0
    for i,cell in enumerate(cells):
        cell['id']=f'phase04b-{i:03d}'
        if cell['cell_type']=='code':
            count+=1
            stream=io.StringIO()
            with contextlib.redirect_stdout(stream):
                exec(compile(''.join(cell['source']),str(path),'exec'),namespace)
            cell['execution_count']=count
            cell['outputs']=[dict(output_type='stream',name='stdout',text=stream.getvalue().splitlines(keepends=True))]
    result=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),
        language_info=dict(name='python',version='3.15.0'),
        phase04b_verification='Ordered code-cell execution in a fresh local Python process; not hosted Colab'),nbformat=4,nbformat_minor=5)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')


def main():
    rows=list(csv.DictReader((CHAPTER/'volatility_comparison.csv').open()))
    primary=[r for r in rows if int(r['horizon_calendar_days'])==30 and float(r['mu'])>0]
    checks=json.loads((CHAPTER/'phase_04b_checks.json').read_text())
    synthetic=json.loads((CHAPTER/'phase_04b_synthetic_checks.json').read_text())
    table='| Model | Vol MAE (pp) | Vol RMSE (pp) | Bias (pp) | QLIKE | 95% coverage | Mean 95% width (USD) | NLL |\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for r in primary:
        vals=[float(r[k]) for k in ('vol_mae','vol_rmse','vol_bias','qlike','coverage95','width95','nll')]
        a,b,c,d,e,f,g=vals
        table+=f"| {r['model']} | {a*100:.2f} | {b*100:.2f} | {c*100:+.2f} | {d:.4f} | {e*100:.2f}% | {f:.2f} | {g:.4f} |\n"
    interpretations={
        'historical_volatility':f"The fixed calibration sigma is {checks['annual_vol']:.2%}. Over 2015–2025, trailing 20-session sigma ranges from {checks['rolling20_min']:.2%} to {checks['rolling20_max']:.2%}; a constant coefficient is a strong simplification. EWMA and rolling estimates adapt at different speeds. The vertical line marks the evaluation split, not a refitting date for the fixed model.",
        'return_diagnostics':f"On 2,263 calibration returns, excess kurtosis is {checks['excess_kurtosis']:.2f}. Lag-one return ACF is {checks['return_acf1']:.3f}, while squared-return ACF is {checks['squared_return_acf1']:.3f}. The Q-Q tails depart sharply from normality. This supports investigating volatility clustering without proving a particular stochastic-volatility model.",
        'forecast_diagnostics':"There are 482 matched primary forecasts. Fixed-volatility MAE is 8.92 annual percentage points versus 9.90 for rolling60 and 9.22 for EWMA. The rolling252 sensitivity has slightly lower MAE (8.82), but worse RMSE and QLIKE than fixed. PIT histograms are descriptive and dependent; the apparent ranking depends on the loss function.",
        'coverage_and_uncertainty':"Fixed 95% intervals cover 98.55% of targets; rolling60 covers 94.40% and EWMA 94.61%. Fixed intervals are wider: mean 72.54 versus 65.43 and 64.84 adjusted USD. Rolling60 minus fixed QLIKE is +0.0608 with paired 95% interval [-0.0449, 0.2531]; EWMA is +0.0201 [-0.0653, 0.1667]. All four nonfixed intervals include zero. Forty-two-origin blocks give only 11.48 rough blocks, not 482 independent observations.",
        'historical_forecasts':"The black realized-volatility curve is aligned to its forecast origin for comparison, but uses subsequent returns and is unavailable at that origin. Forecasts span 18–22 sessions for a nominal 30-calendar-day horizon. Rolling60 lower/upper 2.5% exceedance rates are 4.36%/1.24%, indicating asymmetric misses in this sample. Its mean 95% interval score is 82.77 USD versus fixed 77.96 USD; improved nominal coverage alone does not establish better predictive distributions.",
        'synthetic_options':f"SYNTHETIC only: four near-ATM calls fit one common sigma of {synthetic['common_vol']:.2%}; 32 disjoint contracts test it. Validation MAE falls from 0.2503 USD using the historical reference sigma to 0.1620 USD with the common fit, but only 28.13% of common-fit prices lie within the invented spreads (historical reference: 31.25%). Lower aggregate price error can coexist with worse spread inclusion. The deliberately varying smile is not evidence about AAPL. ATM IV rises from about 24.79% at 14 days to 26.00% at 90 days by construction. Synthetic volume, open interest and timestamps are not fabricated; actual liquidity diagnostics remain blocked.",
        'synthetic_surface':"SYNTHETIC only: 36 invented contracts span strikes 80–120 USD and maturities 14/30/60/90 days. The formula imposes skew and curvature; dots are generated prices inverted to IV, and wire lines only connect those points. Exact individual repricing is an inversion control, not confirmation of a constant-sigma market model. No observed AAPL IV surface is available.",
        'synthetic_gbm':"SYNTHETIC only: 100,000 exact paths use seed 42, common shocks, 21 sessions and mu=27.19%. Every sigma has analytical terminal mean 102.29185 USD from spot 100. Changing sigma from 20% to 40% raises variance from 34.93694 to 140.44921 USD² and moves the median from 102.12150 to 101.61217 USD. MC means are within one standard error; saved quantiles and variances are compared with analytical values. These are illustrative dispersion choices, not an IV forecast or historical model-C evaluation."
    }
    interpretations['historical_gbm_comparison']='Historical-origin control: at 2023-12-29, fixed, rolling60 and EWMA sigma are 29.05%, 15.56% and 13.42%. Target 2024-01-29 is 31 calendar days and 19 sessions later. With common shocks, 100,000 paths and the same physical drift, all analytical mean wealth values are 1.020713. Variances are .006650, .001905 and .001415 per initial dollar squared. Means, variances and 2.5/50/97.5% quantiles pass Monte Carlo checks. This is a matched historical conditional simulation, not a present-day forecast; it uses no IV.'
    introduction='''# Phase 04B: what can the available evidence establish?

Historical AAPL volatility varies substantially and returns have heavy tails and clustered magnitudes. In the retrospective 2024–2025 extension, adaptive historical estimates do not uniformly improve forecasts relative to fixed Phase 04 volatility. Whether **option IV** improves either volatility or stock-price distribution forecasts remains unanswered: no authorized options history or synchronized current chain is available.

Read the [frozen protocol](Phase_04B_Protocol.md), [derivations](Phase_04B_Theory.md), [data availability](Phase_04B_Data.md), then [worked notebook](Market_Application.ipynb) and [conclusion](Conclusion.ipynb). This extends the original AAPL GBM without replacing its parameters, protocol or results. The old holdout was already examined in Phase 04; this is an exploratory extension.
'''
    results=introduction+'\n## Primary historical comparison\n\n'+table+'''
Volatility errors use annualized decimal volatility (table converted to percentage points); price widths and scores use adjusted USD on the snapshot scale. NLL is a price density score, not log-return NLL. All rows use identical origins, targets, physical drift and target definition. The evaluation CSV includes the mu=0 sensitivity, 7/60/90-day horizons, all interval levels, bias, QLIKE, NLL and separate tail rates. At mu=0, primary NLL is 4.1971/4.2760/4.2819 for fixed/rolling60/EWMA, versus 4.1664/4.2542/4.2570 at the calibration drift; this sample's ordering is unchanged, not a general endorsement of the estimated drift. Volatility scores are identical across drift sensitivities by construction. Only paired QLIKE has bootstrap intervals; the other metrics and regimes are descriptive.

## Evidence by figure

'''
    for name,text in interpretations.items():
        results+=f'### {name.replace("_"," ").capitalize()}\n\n![{name}](figures/phase_04b/{name}.png)\n\n{text}\n\n'
    results+='''## Regimes, exercise and limits

Calibration-only rolling60 regime thresholds are 21.12% and 29.53% annual volatility. Primary regime counts are 141/276/65 for low/middle/high. In the high regime, rolling60 MAE is 26.81 pp versus fixed 9.98 pp; in the low regime rolling60 improves MAE (5.62 versus 7.71 pp). These small, overlapping, endogenously selected groups show instability, not a reliable regime-trading rule. See phase_04b_regimes.csv.

The synthetic American put (S=100, K=120, r=4%, q=1%, T=.5, sigma=25%, 800 CRR steps) costs 20.61698 USD versus European 19.88069. European inversion of the American price gives 28.58424% versus American inversion 25.00000%. Continuous yield is an approximation to dated AAPL cash dividends. No American pricing advantage is established on market quotes.

Fixed physical drift remains 27.19% for the primary experiment and zero in a sensitivity. Neither is an option-pricing drift. Later adjusted history is not point-in-time data; daily squared returns omit intraday variation and short-horizon RV is noisy. No parameter uncertainty is propagated. A two-year sample, overlapping horizons, a large volatility episode and a historically selected stock limit inference. ATM IV is not a model-free variance-swap rate, and its difference from realized variance cannot alone identify the variance risk premium.

## Reproduction and blocked work

From the Git root, install requirements.txt with Python, then run (see also [verification](Phase_04B_Verification.md)):

```powershell
py -m experiments.apple_volatility
py -m experiments.volatility_controls
py -m experiments.phase04b_report
py -m experiments.forward
py -m unittest discover -s tests -v
```

Use an installed Python executable in place of `py` if the launcher is broken. Historical reproduction needs the original ignored AAPL snapshot and its exact hash; synthetic controls and saved aggregate interpretation do not need market-data access. No market-data requests or purchases are performed by these commands. Raw prices and row-level ledgers remain local. The report builder executes new notebook code cells in order; it does not certify a Jupyter kernel or hosted Colab runtime.

Market chain diagnostics, quote-quality sensitivities, empirical option_pricing_metrics.csv, historical IV evaluation, and a timestamped current-market forecast are blocked. Next obtain a licensed synchronized snapshot or historical quote archive with rates, dividend assumptions and explicit derived-output rights. Adapt ingestion to its documented fields and freeze any protocol amendments before opening outcomes. Then construct horizon-matched IV and compare model C on the exact intersection of eligible observations. No paid access or future model extension has been authorized. GARCH, time-dependent GBM, local volatility, Heston, variance risk premium and earnings risk remain proposals in the theory file.
'''
    (CHAPTER/'Phase_04B_Results.md').write_text(results,encoding='utf-8')
    setup_md='''## Portable setup and reading order

Run from the repository root or this chapter. On Colab first clone the exact repository:

```python
!git clone https://github.com/mashpotatoio/QF-Personal-Reseach-Learning..git quant-learning
%cd quant-learning
```

Use a repository revision that includes Phase 04B. The next cell installs requirements only if NumPy/SciPy/Matplotlib are missing. No hidden input is downloaded. Restricted raw data must be supplied locally by an authorized user; it is never embedded here. Saved figures and aggregate outputs support offline reading. Hosted Colab has not been verified. See the protocol for seeds, sample definitions and the two time conventions.'''
    market=[md(introduction),md(setup_md),code(SETUP),md('## Inputs and historical mechanics\n\nCompute log returns and origin-time estimates only if the verified local input exists. Otherwise saved aggregate evidence remains readable. Sample variance uses ddof=1; annual sigma is sqrt(252)*daily sigma. EWMA uses lambda=.94 and zero daily mean. See the theory file for derivations.'),code('''import numpy as np
from experiments.apple_gbm import source, CACHE
from experiments.apple_volatility import estimates
if CACHE.exists():
    dates, price = source()
    r = np.diff(np.log(price))
    calibration = r[dates[1:] < np.datetime64('2024-01-01')]
    print('Calibration returns:', len(calibration))
    print('Annual historical sigma:', np.std(calibration, ddof=1) * np.sqrt(252))
    print('Price drift:', 252 * (calibration.mean() + calibration.var(ddof=1)/2))
else:
    print('Blocked raw-price reproduction: authorized AAPL snapshot missing. No synthetic substitution.')''')]
    for name in ('historical_volatility','return_diagnostics'):
        market.append(figure(name,interpretations[name]))
    market.extend([md('## Walk-forward results\n\n'+table),code('''with (chapter / 'volatility_comparison.csv').open() as handle:
    rows = list(csv.DictReader(handle))
print('Aggregate rows:', len(rows))
for row in rows:
    if row['horizon_calendar_days'] == '30' and float(row['mu']) > 0:
        print(row['model'], 'n=', row['n'], 'QLIKE=', round(float(row['qlike']), 4),
              '95% coverage=', round(float(row['coverage95']), 4))''')])
    for name in ('forecast_diagnostics','coverage_and_uncertainty','historical_forecasts'):
        market.append(figure(name,interpretations[name]))
    market.extend([md('## Synthetic BSM inversion and exercise-style control\n\nRisk-neutral BSM uses r-q; physical GBM uses mu. Synthetic controls do not establish an AAPL smile or option pricing fit. $d_1=[\\ln(S/K)+(r-q+\\sigma^2/2)T]/(\\sigma\\sqrt{T})$, $d_2=d_1-\\sigma\\sqrt{T}$; Vega is positive but can be tiny.'),code('''from experiments.implied_volatility import bsm, implied_vol, total_variance_iv
p = bsm(100, 100, .05, 0, .2, 1)
iv = implied_vol(p, 100, 100, .05, 0, 1)
print('Synthetic call price:', p, 'Recovered IV:', iv.volatility, 'Vega:', iv.vega)
print('Total-variance interpolation:', total_variance_iv([.1,.3], [.2,.4], .2))
assert abs(iv.volatility-.2) < 1e-8
print(json.loads((chapter/'phase_04b_synthetic_checks.json').read_text())['american'])''')])
    for name in ('synthetic_options','synthetic_surface','synthetic_gbm','historical_gbm_comparison'):
        market.append(figure(name,interpretations[name]))
    market.extend([md('## Exercise: why does sigma change the median but not the mean?\n\nChange sigma=.20 to .40 below, then change mu to zero. Predict the mean and median before running. A fixed volatility per origin remains a constant-coefficient conditional forecast, even when estimates change across origins.'),code('''from experiments.apple_volatility import distribution
sigma, mu, t = .20, .27191741093243366, 21/252
print('Analytic mean:', 100*np.exp(mu*t))
print('Analytic median:', distribution(100,mu,sigma*sigma*t,t,0))
# Separate sensitivity: change EWMA lambda with a deterministic synthetic return series.
synthetic_returns=np.random.default_rng(42).normal(0,.02,500)
for decay in (.94,.97):
    print('Synthetic EWMA annual variance, lambda=',decay, estimates(synthetic_returns,.09,decay=decay)['EWMA'][-1])'''),md('## What remains unanswered?\n\nNo IV-versus-RV forecast comparison has been run. A current market forecast cannot be saved without synchronized authorized inputs. The [data contract](Phase_04B_Data.md) describes the missing fields and rights. [Results](Phase_04B_Results.md) records all limitations; [Conclusion](Conclusion.ipynb) answers the four research questions. Proposed GARCH, local volatility, Heston and earnings-risk extensions require separate approval.')])
    notebook(market,CHAPTER/'Market_Application.ipynb')
    conclusion=[md('''# Phase 04B conclusion

**Does option-implied volatility improve AAPL forecasts? The available evidence cannot answer that yet.** Historical-return and synthetic stages are complete. Authorized market option observations are missing, so the market-IV stage is blocked. No historical IV observations or successful IV backtest have been invented.

1. **How does historical volatility evolve?** It clusters and varies materially: rolling20 spans 7.63%–108.12% over the available 2015–2025 sample. Calibration excess kurtosis is 5.40 and squared-return lag-one ACF is .285.
2. **Can one BSM sigma explain AAPL options?** Not tested on AAPL quotes. Synthetic varying-IV calls demonstrate how to fit on four near-ATM contracts and test on 32 others. A fitted common sigma improves synthetic MAE but leaves pricing errors across moneyness and maturity. Individual IV repricing is not validation.
3. **Does IV forecast realized volatility better?** Blocked. Among historical controls, the fixed parameter has lower 30-day MAE than rolling60 or EWMA, but loss rankings differ and paired intervals include zero.
4. **Does IV improve GBM probabilistic forecasts?** Blocked. Analytically, changing variance at fixed physical price drift changes dispersion and median, but not expected terminal price. Synthetic shared-shock controls verify this.

The original Phase 04 calibration, accepted results, protocol and figures remain intact. This extension changes horizons and estimators in separately identified files and uses the same adjusted-close total-return proxy only for historical controls. It does not equate adjusted close with ex-dividend option spot.
'''),md(setup_md),code(SETUP),md('## Primary historical evidence\n\n'+table),code('''summary=json.loads((chapter/'phase_04b_checks.json').read_text())
print('Historical IV status:', summary['historical_iv_status'])
with (chapter/'volatility_comparison.csv').open() as f:
    comparison=list(csv.DictReader(f))
for row in comparison:
    if row['horizon_calendar_days']=='30' and row['model'] in ('fixed','rolling60','EWMA') and float(row['mu'])>0:
        print(row['model'], 'paired QLIKE difference interval:',row['paired_qlike_low'],row['paired_qlike_high'])'''),figure('coverage_and_uncertainty',interpretations['coverage_and_uncertainty']),md('''## Data, uncertainty and next steps

The Yahoo adjusted-price snapshot is hash verified and raw data remain ignored locally; redistribution rights are unconfirmed. Historical outputs use later revised adjusted history and an already studied 2024–2025 period. Only about 11.5 rough 42-origin blocks support the primary bootstrap. No claim of statistical superiority, directional-return prediction or trading profitability follows.

Acquire an authorized historical chain or synchronized current snapshot, with maturity-matched rates, dividends, timestamp conventions and derived-output rights. No purchase has been made. A current snapshot supports a cross-section and an immutable prospective forecast, not a retrospective IV backtest. Before the IV comparison, use consistent split-adjusted ex-dividend price targets across all models and freeze provider-specific protocol amendments. Then evaluate matched horizons and dates with dependence-aware uncertainty.

[Full results and verification commands](Phase_04B_Results.md) · [Derivations and proposed future research](Phase_04B_Theory.md) · [Data requirements](Phase_04B_Data.md) · [Worked application](Market_Application.ipynb).

The owner authorized publication of Phase 04B research. AI instructions, local workflow notes, raw data and observation-level ledgers are excluded. Local ordered code-cell execution is recorded; hosted Colab verification is outstanding.
''')]
    notebook(conclusion,CHAPTER/'Conclusion.ipynb')
    root=Path('Simulation.ipynb'); nb=json.loads(root.read_text(encoding='utf-8'))
    # Idempotently replace only this extension; preserve all accepted sections.
    nb['cells']=[c for c in nb['cells'] if not c.get('metadata',{}).get('phase04b')]
    extra=[md('## Phase 04B — historical versus implied volatility\n\nHistorical-only and synthetic stages are complete; empirical IV comparison is blocked. [Application](04_GBM_and_Risk_Analysis/Market_Application.ipynb) · [Conclusion](04_GBM_and_Risk_Analysis/Conclusion.ipynb) · [Results](04_GBM_and_Risk_Analysis/Phase_04B_Results.md).')]
    for name in ('historical_volatility','return_diagnostics','coverage_and_uncertainty','synthetic_options','synthetic_gbm'):
        extra.append(figure(name,interpretations[name]))
    for i,c in enumerate(extra):
        c['metadata']['phase04b']=True
        c['id']=f'phase04b-root-{i}'
    nb['cells'].extend(extra)
    root.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print('Built results, application, conclusion and root overview; new code cells executed without errors.')


if __name__=='__main__':
    main()
