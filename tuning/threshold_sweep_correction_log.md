# Stage 7 Threshold Sweep Correction Log

1. **What the original issue was**:
   - In `tuning/tune_random_forest.py` (`L175-183`), `best = ranked[0]` selected the top candidate by `fold_macro_f1_mean` (`exp02_balanced`, `0.8400`) and ran the OOF threshold sweep (`0.35–0.55`) on `exp02_balanced` rather than the subsequently selected `exp07_bal_d15_l3` (`0.8364 ± 0.0720`, chosen for higher Incorrect Recall `0.6511` and `min_samples_leaf=3` regularization).
2. **Which configuration was originally used**: `exp02_balanced` (`max_depth=None, min_samples_leaf=1, class_weight="balanced"`).
3. **Which configuration was supposed to be used**: `exp07_bal_d15_l3` (`max_depth=15, min_samples_leaf=3, class_weight="balanced"`).
4. **What was corrected**:
   - Created standalone [threshold_sweep_exp07.py](file:///c:/Users/rand/Desktop/rehabpose/tuning/threshold_sweep_exp07.py) to regenerate OOF predicted probabilities for `exp07_bal_d15_l3` on the exact same 20 training subjects (`n=849`) and 5-fold `StratifiedGroupKFold` splits, and executed the threshold sweep (`0.35, 0.40, 0.45, 0.50, 0.55`) into [threshold_sweep_exp07.csv](file:///c:/Users/rand/Desktop/rehabpose/tuning/threshold_sweep_exp07.csv).
   - Preserved all historical Stage 6 and Stage 7 files (`tuning_results.json`, `hyperparameter_experiments.csv`, `selected_model_config.json`, `stage7_report.md`, `baseline_*`) untouched.
5. **Whether the selected threshold changed**: **No** — `selected_model_config.json` remains at `0.50` (`0.45` is documented as an optional +0.0033 Macro-F1 / +0.0383 Incorrect Recall alternative pending explicit user decision).
6. **Whether Macro-F1 and other reported Stage 7 metrics changed**: **No** — at `0.50`, `exp07_bal_d15_l3` reproduces the exact Stage 7 metrics (`OOF Macro-F1 = 0.8422`, `Accuracy = 0.8857`, `Correct Recall = 0.9756`, `Incorrect Recall = 0.6511`, `CM = [[599, 15], [82, 153]]`).
7. **Whether any test data was accessed**: **NO** — `test_kinematic_v1.csv` was never loaded, inspected, or evaluated.
