# Stage 7 Report — Internal Validation & Hyperparameter Tuning

Script: [tune_random_forest.py](file:///c:/Users/rand/Desktop/rehabpose/tuning/tune_random_forest.py)  
Selected config: [selected_model_config.json](file:///c:/Users/rand/Desktop/rehabpose/tuning/selected_model_config.json)  
CV comparison: [cv_comparison_report.md](file:///c:/Users/rand/Desktop/rehabpose/tuning/cv_comparison_report.md)

## 1. Scientific Findings

1. **`class_weight="balanced"` substantially improves Incorrect detection**:
   - Relative to the unweighted baseline (`exp01`, OOF Macro-F1 `0.7966`, Incorrect Recall `0.5319`), adding `class_weight="balanced"` (`exp02`, `exp05`, `exp07`) raises OOF Macro-F1 by **+4.5 percentage points** (`0.8422–0.8425`) and Incorrect Recall by **+11–12 percentage points** (`0.6426–0.6511`), while keeping Correct Recall above `0.975` and reducing fold-to-fold Macro-F1 standard deviation (`0.1046` → `0.0710–0.0737`).
   - `class_weight="balanced_subsample"` (`exp03, exp10–12`) consistently underperformed `"balanced"` (`~0.800–0.817` Macro-F1).
2. **Depth & Leaf Regularization**:
   - Without `class_weight`, depth/leaf constraints (`exp13, exp14`) slightly degraded performance (`0.7871, 0.7771` Macro-F1).
   - With `class_weight="balanced"`, moderate regularization (`max_depth=15, min_samples_leaf=3` in `exp07_bal_d15_l3`) matched unregularized `exp02_balanced` in Macro-F1 (`0.8422` vs `0.8425`), achieved higher Incorrect Recall (`0.6511` vs `0.6426`), and slightly improved fold stability (`std = 0.0720` vs `0.0737`) while preventing single-sample leaves.
   - Increasing `n_estimators` to `400` or `max_features` to `0.25` did not improve CV Macro-F1.
3. **Threshold Trade-Off**:
   - Standard `0.50` threshold maximizes OOF Macro-F1 (`0.8463` / `0.8422`) with `0.9756–0.9805` Correct Recall. Lowering to `0.40` increases Incorrect Recall to `0.7319` at the cost of `45` false alarms (`0.9267` Correct Recall). We retain `0.50` to avoid overfitting a custom threshold to 20 subjects.
4. **Persistent Cohort/Class Confounding**:
   - Inter-subject variance in Incorrect Recall remains substantial (`std = 0.1545` across folds), reflecting the underlying cohort/class confounding (`1xx/3xx` vs `2xx`) that hyperparameter tuning cannot eliminate.

## 2. Final Selected Model (`exp07_bal_d15_l3`)

- `n_estimators = 200`, `max_depth = 15`, `min_samples_split = 2`, `min_samples_leaf = 3`, `max_features = "sqrt"`, `class_weight = "balanced"`, `random_state = 42`, threshold `0.50`.
- **Stage 7 Status**: **PASSED** — Frozen test set was not touched. Ready for **Stage 8** (Final Test Evaluation) upon approval.
