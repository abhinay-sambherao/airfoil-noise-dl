# Airfoil Self-Noise Prediction with Deep Learning

Deep Learning Project 2 — regression with dense neural networks on the NASA Airfoil Self-Noise dataset (UCI).

**Author:** Abhinay Sambherao (100008187)  
**Course:** Machine Learning / Deep Learning  
**Presentation:** 9 December 2026 (per project brief)  
**Final report:** this README (summary) + notebooks/reports (full evidence)

## Project summary

- **Goal:** predict scaled sound pressure level (SPL, dB) from airfoil experimental conditions, and evaluate whether a neural network is justified over classical baselines.
- **Dataset:** UCI Airfoil Self-Noise — 1,503 rows, 5 inputs, 1 continuous target.
- **Inputs:** frequency (Hz), angle of attack (deg), chord length (m), free-stream velocity (m/s), suction-side displacement thickness (m).
- **Target:** scaled sound pressure level (dB).
- **Split:** configuration-group split (70/15/15 by physical setup) to avoid leakage across related experimental conditions. Test set reserved for final evaluation.
- **Best classical baseline (val):** Gradient Boosting (RMSE 2.45 dB).
- **Best neural network:** dense MLP `[128,128,64]`, ReLU, Adam (lr=0.01), no dropout/L2, early stopping.
- **Final test (held out, dB):**

| Model | MAE | RMSE | MSE | R² |
|---|---:|---:|---:|---:|
| Mean predictor | 5.682 | 7.001 | 49.016 | -0.033 |
| Median predictor | 5.723 | 7.150 | 51.117 | -0.078 |
| Ridge regression | 3.384 | 4.235 | 17.938 | 0.622 |
| Random Forest | 2.283 | 3.249 | 10.557 | 0.777 |
| Gradient Boosting | 2.388 | 3.153 | 9.942 | 0.790 |
| Best NN (128-128-64) | 2.112 | 2.859 | 8.174 | 0.828 |

**Conclusion:** the NN beats naive/linear baselines and slightly outperforms strong tree baselines on this grouped split. Deep learning is justified as a competitive nonlinear approximator, but the gain over Gradient Boosting is modest; the grouped split and baselines are the key trust checks.

## Repository structure

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/airfoil_self_noise.dat
│   └── processed/            # generated train/val/test CSVs
├── docs/
│   └── Project2_Deep_Learning_Airfoil.pdf
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_baselines.ipynb
│   ├── 03_sanity_checks_and_nn_development.ipynb
│   └── 04_evaluation_error_analysis_deployment.ipynb
├── src/
│   ├── data.py               # loading + grouped split
│   └── metrics.py            # MAE/MSE/RMSE/R2
├── reports/
│   ├── figures/
│   ├── data_audit.json
│   ├── baseline_results.json
│   ├── nn_experiments.csv
│   └── final_results.json
├── models/                   # generated scaler/models
├── scripts/
└── slides/
```

## Task coverage (brief checklist)

| Brief task | Where |
|---|---|
| Task 1 — Data understanding (EDA, missing/outliers, relationships, scaling/transform justification) | `notebooks/01_data_understanding.ipynb`, `reports/figures/01-07*`, `reports/data_audit.json` |
| Task 2 — Classical baselines (>=2 models) | `notebooks/02_baselines.ipynb`, `reports/baseline_results.json` |
| Task 3 — Mean/median predictors + discussion | `notebooks/02_baselines.ipynb` (Task 3 section) |
| Task 4 — Sanity checks / pipeline verification (initial loss expected vs observed, learning, tiny-batch overfit, gradients, preprocessing fit on train only) | `notebooks/03_sanity_checks_and_nn_development.ipynb` (Task 4 section), `reports/figures/11_sanity_memorization.png` |
| Task 5 — NN development (systematic experiments, learning curves, justification, what/why/expected/observed) | `notebooks/03_sanity_checks_and_nn_development.ipynb` (Task 5 section), `reports/figures/12-13*`, `reports/nn_experiments.csv` |
| Task 6 — Final evaluation (MAE/MSE/RMSE in dB, same test set, comparison across conditions, computational cost) | `notebooks/04_evaluation_error_analysis_deployment.ipynb`, `reports/figures/14-15*`, `reports/final_results.json` |
| Task 7 — Error analysis / critical interpretation | `notebooks/04_evaluation_error_analysis_deployment.ipynb`, `reports/figures/16-17*` |
| Task 8 — Deployment / monitoring / risks | `notebooks/04_evaluation_error_analysis_deployment.ipynb` (Task 8 section) |
| Final reflection | `notebooks/04_evaluation_error_analysis_deployment.ipynb` (Reflection section) + README |
| Presentation (10 min) | `slides/airfoil_dl_presentation.pptx` / `.pdf` |

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run notebooks in order (or execute as scripts)
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_understanding.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_baselines.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_sanity_checks_and_nn_development.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/04_evaluation_error_analysis_deployment.ipynb
```

## Key decisions

- **No row leakage:** split by physical configuration (106 configs), not random rows.
- **No target transform:** SPL is already in dB and approximately symmetric.
- **Scaling:** `StandardScaler` fit on training data only; applied to val/test.
- **Sanity checks:** initial loss scale, learning-curve decrease, tiny-batch memorisation, gradient flow, preprocessing leakage check.
- **NN selection:** validation RMSE; test used once for final report.
- **Metrics:** MAE/RMSE in dB, MSE in dB², plus R².

## Limitations

- Small dataset (1,503 rows / 106 configs): one grouped holdout has variance.
- No uncertainty quantification; point predictions only.
- Extrapolation outside observed experimental domain is unreliable.
- NN gain over Gradient Boosting is modest; for this tabular size, tree ensembles remain strong.

## Deployment / monitoring (summary)

Use only for design-screening decision support, with input-range checks, out-of-domain warnings, prediction logging, drift monitoring, periodic retraining on new labelled measurements, and fallback to wind-tunnel/validated engineering methods for critical decisions.
