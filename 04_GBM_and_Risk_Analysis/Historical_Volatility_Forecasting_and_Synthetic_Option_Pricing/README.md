# Earlier background material

This folder preserves the earlier historical-volatility forecasts and synthetic teaching examples. They do not answer whether a common Black–Scholes volatility explains actual AAPL option prices. Start with the chapter's [actual option study](../Phase_04B_Results.md), [application](../Market_Application.ipynb) and [conclusion](../Conclusion.ipynb).

The accepted original Phase 04 GBM study remains outside this folder and unchanged. This folder contains only the later off-focus extension: historical/rolling/EWMA comparisons, synthetic option controls, their reports/notebooks/figures, aggregate tables and supporting code. Old statements about source availability describe the earlier background checkpoint, not the current option study.

To reproduce this background from the Git root with the original local AAPL snapshot:

```powershell
py "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code/apple_volatility.py"
py "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code/volatility_controls.py"
py "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code/phase04b_report.py"
py -m unittest discover -s "04_GBM_and_Risk_Analysis/Historical_Volatility_Forecasting_and_Synthetic_Option_Pricing/background_code" -p test_apple_volatility.py -v
```

These commands write background outputs here. They do not replace the chapter's actual-quote application, conclusion or project overview. Raw data and row-level ledgers remain under ignored data/.
