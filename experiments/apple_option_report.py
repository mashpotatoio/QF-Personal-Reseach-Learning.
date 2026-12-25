"""Publish the actual-quote constant-volatility analysis and portable notebooks."""
import base64
import contextlib
import csv
import io
import json
from pathlib import Path

CHAPTER=Path('04_GBM_and_Risk_Analysis')
ARCHIVE='Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing'


def markdown(text):return dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True))


def code(text):return dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),outputs=[],execution_count=None)


def figure(name,interpretation):
    cell=markdown(f'### {name.replace("_"," ").capitalize()}\n\n![{name}](attachment:{name}.png)\n\n{interpretation}')
    cell['attachments']={name+'.png':{'image/png':base64.b64encode((CHAPTER/'figures'/'phase_04b_market'/(name+'.png')).read_bytes()).decode()}}
    return cell


def notebook(cells,path):
    namespace={'__name__':'__notebook__'};count=0
    for i,cell in enumerate(cells):
        cell['id']=f'option-study-{i:03d}'
        if cell['cell_type']=='code':
            count+=1;stream=io.StringIO()
            with contextlib.redirect_stdout(stream):exec(compile(''.join(cell['source']),str(path),'exec'),namespace)
            cell.update(execution_count=count,outputs=[dict(output_type='stream',name='stdout',text=stream.getvalue().splitlines(keepends=True))])
    path.write_text(json.dumps(dict(cells=cells,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python'),language_info=dict(name='python')),nbformat=4,nbformat_minor=5),ensure_ascii=False,indent=1)+'\n',encoding='utf-8')


SETUP='''from pathlib import Path
import os, sys, json, csv, importlib.util, subprocess
candidates=[Path.cwd(),*Path.cwd().parents,Path.cwd()/'quant-learning']
root=next((p for p in candidates if (p/'experiments/apple_option_cross_section.py').exists()),None)
if root is None:
    raise RuntimeError('Clone or upload the repository, then run from its root or chapter directory.')
os.chdir(root)
if str(root) not in sys.path:sys.path.insert(0,str(root))
if any(importlib.util.find_spec(m) is None for m in ('numpy','scipy','matplotlib')):
    subprocess.check_call([sys.executable,'-m','pip','install','-r','requirements.txt'])
chapter=root/'04_GBM_and_Risk_Analysis'
summary=json.loads((chapter/'option_cross_section_summary.json').read_text())
with (chapter/'option_pricing_metrics.csv').open() as f: metrics=list(csv.DictReader(f))
print('Actual delayed Nasdaq AAPL option quotes; stock reference date 2026-12-24.')
print('Contract quote timestamps are not supplied; the study is exploratory.')'''


def main():
    summary=json.loads((CHAPTER/'option_cross_section_summary.json').read_text())
    with (CHAPTER/'option_pricing_metrics.csv').open() as f:metrics=list(csv.DictReader(f))
    with (CHAPTER/'option_maturity_metrics.csv').open() as f:terms=list(csv.DictReader(f))
    common=summary['common_volatility']
    intro=f'''# Can one Black–Scholes volatility explain AAPL option prices?

**Under the stated inputs, one common European BSM volatility cannot fit all selected bid–ask intervals in this actual delayed-market snapshot.** IV varies across strikes and maturities. This supports using constant volatility as a simplifying approximation, rather than treating it as an exact description of the observed cross-section.

This is conditional evidence: Nasdaq supplies no contract quote timestamps, so quote synchronization cannot be established. Rate and dividend inputs are approximations, and AAPL options permit American exercise. The study does not isolate which limitation causes every pricing error and does not establish a synchronized statistical rejection of BSM.

The data are actual market bid/ask observations, **not synthetic option prices**. Stock reference: December 24, 2026, USD 345.67. Of 588 returned rows (including expiry headings), filters retain {summary['selected_calls']} calls and {summary['selected_puts']} puts across seven usable expirations. Fit {common:.2%} on {summary['calibration_calls']} near-ATM calls and evaluate {summary['validation_calls']} separate calls. Puts are a separate validation diagnostic and are never used in the fit.
'''
    table='| Validation set | Model | n | MAE (USD) | RMSE (USD) | Mean absolute error / spread | Within spread |\n|---|---|---:|---:|---:|---:|---:|\n'
    for r in metrics:
        table+=f"| {r['kind']} | {r['model']} | {r['n']} | {float(r['mae']):.4f} | {float(r['rmse']):.4f} | {float(r['absolute_error_full_spreads']):.3f} | {float(r['within_spread']):.2%} |\n"
    interpretations={
        'market_iv_smiles':f"Across 97 selected calls, midpoint European IV ranges from {summary['call_iv_min']:.2%} to {summary['call_iv_max']:.2%}. Each point is an observed bid–ask midpoint inverted through BSM, and each vertical segment is the corresponding bid/ask IV interval where both inversions are identified. The horizontal {common:.2%} line is fitted only on 27 near-ATM calls. Systematic downward skew in several expiries challenges the flat-sigma cross-section. IV is a model coordinate; these inversions are not themselves pricing validation. Missing segments denote boundary/nonidentified inversions, not zero uncertainty.",
        'market_term_and_residuals':"Strike-interpolated ATM IV rises from about 14.3% at 11 days to 24.9% at 57 days, then is about 24.7% at 85 days. ATM points require bracketing strikes; line segments only connect maturities and are not additional quotes. The right panel uses only 70 validation calls. The common fit is inside 18 spreads (25.71%); errors average 3.057 full spreads in absolute value. Term variation explains part of the mismatch, but the maturity-specific model still misses many spreads. No single short-dated IV should be applied to every maturity.",
        'market_iv_surface':"The 97 points are actual quote-implied IVs at seven expiries. The translucent triangular mesh is interpolation between those points, not additional market observations or an arbitrage-free fitted surface. The 14.08%–32.35% span reflects strike and maturity variation plus potential quote/model-input error. This visualization summarizes the common-volatility problem; it does not validate a local-volatility model.",
        'market_prices_and_errors':"Common-volatility BSM validation-call MAE is USD 0.8346 and RMSE USD 1.0916, versus USD 1.9801 and USD 2.2844 at the 29.05% historical reference sigma. Maturity-specific fits reduce MAE to USD 0.5576, but do not eliminate strike-dependent residuals. The diagonal comparison can visually hide economically meaningful errors; bid–ask-scaled errors in the preceding figure provide the relevant quote benchmark."
    }
    inference='''## Is a common sigma compatible with the quoted spreads?

For each quote invert bid and ask to an allowable volatility interval. Because European option price increases with sigma, a common sigma can price every interval only if max(bid IV) <= min(ask IV). This tests feasibility over all sigma values; it does not merely test whether one particular numerical optimizer found a good fit.

Among 63 validation calls with both endpoint IVs identified, max(bid IV)=28.7595% and min(ask IV)=15.1029%. Their intersection is empty. Seven other validation calls have boundary/nonidentified endpoint inversions and are not silently assigned precise intervals. Removing low-vega or unsynchronized problems would require separately specified checks; one selected call is flagged low vega.

Within maturity, six of the seven expiry subsets also have empty intersections; the remaining subset has only one validation quote and is uninformative about skew. Thus maturity differences alone do not explain all the mismatch. This is a deterministic inconsistency under the assumed inputs, not a p-value or evidence that the quotes were simultaneously executable.

The intersection remains empty in all 12 predefined scenarios, including spot +/-0.5%, rates +/-100bp, zero/doubled dividend yield, valuation one day earlier, spread cutoffs 10%/30% and open-interest cutoffs 50/200. Spot scenarios change fitted sigma to 24.45%/20.00%; input uncertainty matters. These one-at-a-time scenarios are not a joint robust optimization and cannot bound unknown quote staleness.

## Does American exercise resolve it?

The common-volatility American CRR call result is nearly the same as European BSM; inspect the metrics table for the exact inclusion rate and error. For puts, American CRR reduces MAE from USD 0.9414 to USD 0.8664, but only 11.63% fall within the quoted spreads. This is not a separately optimized American model: it uses the European-calibrated common sigma to isolate the exercise adjustment. Continuous dividend yield does not represent dated cash-dividend jumps.

Mean absolute 400-versus-800-step price differences are USD 0.00205 for calls and USD 0.00187 for puts; maxima are USD 0.01084/0.01007. These are numerical convergence diagnostics, not bounds on model error. The data do not establish that all deviations come from volatility rather than exercise, dividends, carry or synchronization.
'''
    reproduction=f'''## Inputs, reproduction and limits

Read the [pre-fit cross-sectional protocol](Phase_04B_Cross_Section_Protocol.md), [pricing derivation](Phase_04B_Theory.md) and [data provenance](Phase_04B_Data.md). The source manifest and SHA-256 values are in option_cross_section_summary.json. Raw Nasdaq responses, rate-page observations and contract ledgers remain local under data/phase04b/. This protects the raw dataset; no unrestricted data-redistribution license is asserted.

Rates are lagged Treasury constant-maturity par-yield proxies read from FRED for 2026-12-22, released December 23: 1/3/6-month yields 4.34%/4.45%/4.65%. Interpolate annual par yields by maturity (flat below one month) and convert r=2*ln(1+y/2). These are not bootstrapped OIS zero rates. Dividend yield is four times the latest declared USD 0.27 quarterly dividend divided by spot, or 0.31244%/year; future dividends are not known. Maturity uses ACT/365 from the assumed December 24 13:00 EST early close to 16:00 EST on expiration. Neither quote age nor spot/option synchronization is available.

Run from the Git root with Python and requirements.txt installed:

```powershell
py -m experiments.apple_option_cross_section
py -m experiments.apple_option_report
py -m unittest discover -s tests -v
```

The first command requires the exact locally archived raw snapshots; it checks hashes and does not silently fetch replacement quotes. The report and notebooks use public aggregate outputs and embedded derived figures, so they remain readable without the raw data. Fresh market collection requires new snapshot provenance and a date-specific input amendment. Notebook code cells were executed locally in order; hosted Colab has not been tested.

The [application](Market_Application.ipynb) and [conclusion](Conclusion.ipynb) focus on this actual option-price question. The earlier historical-volatility forecasts and synthetic teaching material are preserved separately in [{ARCHIVE}](<{ARCHIVE}/>). They do not serve as evidence for this market cross-section. Original accepted Phase 04 research is unchanged. Historical IV forecasting, a synchronized market test and a prospective price forecast remain separate unfinished questions.
'''
    report=intro+'\n## Disjoint-contract pricing results\n\n'+table+'\n'+inference
    for name,text in interpretations.items():report+=f'\n## {name.replace("_"," ").capitalize()}\n\n![{name}](figures/phase_04b_market/{name}.png)\n\n{text}\n'
    report+='\n'+reproduction
    (CHAPTER/'Phase_04B_Results.md').write_text(report,encoding='utf-8')
    setup_md='''## Setup

Open inside the repository root or Chapter 04. For Colab, clone the exact repository and change directory before executing:

```python
!git clone https://github.com/mashpotatoio/QF-Personal-Reseach-Learning..git quant-learning
%cd quant-learning
```

The next cell installs requirements only when NumPy/SciPy/Matplotlib are missing. It makes no market-data request. Raw quotes are not embedded. Reading the saved aggregate evidence requires no raw-data access.'''
    cells=[markdown(intro),markdown(setup_md),code(SETUP),markdown('## Question, equation and fair test\n\nFor $C=S e^{-qT}\\Phi(d_1)-K e^{-rT}\\Phi(d_2)$, the unknown common parameter is $\\sigma$. Fit it using only selected near-ATM calibration calls. Test on other contracts. Inverting each contract separately only maps its quote into IV; it is not evidence that one sigma explains all prices. See the [derivation](Phase_04B_Theory.md) for risk-neutral assumptions, $d_1,d_2$, vega and American exercise.'),code('''print('Calibration calls:',summary['calibration_calls'],'Separate validation calls:',summary['validation_calls'])
print('Common fitted sigma:',summary['common_volatility'])
for row in metrics:
    print(row['kind'],row['model'],'MAE USD',round(float(row['mae']),4),'within spread',round(float(row['within_spread']),4))'''),markdown(table)]
    for name,text in interpretations.items():cells.append(figure(name,text))
    cells.extend([markdown(inference),code('''bounds=summary['call_validation_intersection']
print('Joint lower sigma:',bounds['lower'],'Joint upper sigma:',bounds['upper'])
print('A common sigma fits every identified quote interval:',bounds['compatible'])
assert bounds['compatible'] == (bounds['lower'] <= bounds['upper'])'''),markdown('## Recompute from actual local quotes, when available\n\nNo synthetic quotes are substituted if the raw snapshot is missing.'),code('''from experiments.apple_option_cross_section import select,split,fit,LOCAL
if (LOCAL/'nasdaq-cross-section.json').exists():
    raw=json.loads((LOCAL/'nasdaq-cross-section.json').read_text())
    rates=json.loads((LOCAL/'cross_section_rates.json').read_text())
    selected,rejections=select(raw,rates,345.67,4*.27/345.67)
    sample=split(selected)
    print('Recomputed common IV:',fit(sample),'selected contracts:',len(sample))
else:
    print('Raw market recomputation unavailable. Saved aggregate results are displayed above.')'''),markdown('## Parameter exercise\n\nBefore executing, predict how a 1% higher risk-free rate changes call price at fixed sigma and the IV recovered from a fixed observed premium. Recompute the predefined rate sensitivity from the local sample, if available, using sensitivity(sample,"rate +100bp",rate_shift=.01). Compare against option_quote_sensitivity.csv. Do not change eligibility rules after viewing the resulting errors.'),markdown(reproduction)])
    notebook(cells,CHAPTER/'Market_Application.ipynb')
    conclusion=[markdown('# Conclusion: can AAPL volatility be assumed constant in Black–Scholes?\n\n'+intro.split('\n',2)[2]),markdown(setup_md),code(SETUP),markdown(table),figure('market_iv_smiles',interpretations['market_iv_smiles']),markdown(inference),code('''print('Common volatility:',summary['common_volatility'])
print('Bid–ask interval compatibility:',summary['call_validation_intersection'])
print('Missing quote timestamps:',not summary['actual_quote_timestamps_available'])'''),markdown('## Practical interpretation\n\nA single constant sigma is useful for learning pricing mechanics and as a benchmark, but it does not reproduce this selected AAPL cross-section within quoted spreads under the stated assumptions. A surface of contract-specific IVs describes the discrepancy; it does not validate the constant-volatility model. These results do not prove volatility is the only source of errors, predict stock direction, establish trading profits or answer whether IV forecasts future realized volatility. Obtain synchronized quotes and a better dividend/zero-rate specification before a stronger empirical claim.\n\n'+reproduction)]
    notebook(conclusion,CHAPTER/'Conclusion.ipynb')
    root=Path('Simulation.ipynb');nb=json.loads(root.read_text(encoding='utf-8'))
    nb['cells']=[c for c in nb['cells'] if not c.get('metadata',{}).get('phase04b')]
    extra=[markdown('## Phase 04B — actual AAPL option prices and constant BSM volatility\n\n'+intro.split('\n',2)[2]+'\n\n[Application](04_GBM_and_Risk_Analysis/Market_Application.ipynb) · [Conclusion](04_GBM_and_Risk_Analysis/Conclusion.ipynb).')]
    extra.extend(figure(n,t) for n,t in interpretations.items())
    for i,c in enumerate(extra):c['metadata']['phase04b']=True;c['id']=f'option-overview-{i}'
    nb['cells'].extend(extra);root.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print('Built actual-quote results, application, conclusion and project overview; notebook code cells executed.')


if __name__=='__main__':main()
