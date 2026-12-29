# Stage 7 OOF Threshold Sweep Report — `exp07_bal_d15_l3`

Script: [threshold_sweep_exp07.py](file:///c:/Users/rand/Desktop/rehabpose/tuning/threshold_sweep_exp07.py)  
Results CSV: [threshold_sweep_exp07.csv](file:///c:/Users/rand/Desktop/rehabpose/tuning/threshold_sweep_exp07.csv)

## 1. Scope & Integrity

- **Configuration**: `exp07_bal_d15_l3` (`n_estimators=200, max_depth=15, min_samples_split=2, min_samples_leaf=3, max_features="sqrt", class_weight="balanced", random_state=42, n_jobs=-1`).
- **Data**: `data/processed/train_kinematic_v1.csv` (**20 training subjects, `n = 849`**) only.
- **Validation**: Exact same 5-fold `StratifiedGroupKFold` (`0` subject overlap; OOF predicted probabilities `P(Incorrect)`).
- **Test Data**: **Never loaded, inspected, or used.**

## 2. Out-of-Fold Threshold Sweep Results

| Threshold `P(Incorrect)` | Accuracy | Macro Precision | Macro Recall | Macro-F1 | Correct Recall | Incorrect Recall | Incorrect Precision | Confusion Matrix `[[CC, CI], [IC, II]]` |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `0.35` | 0.8410 | 0.8006 | 0.8388 | 0.8143 | 0.8436 | **0.8340** | 0.6712 | `[[518, 96], [39, 196]]` |
| `0.40` | 0.8598 | 0.8256 | 0.8230 | 0.8243 | 0.9055 | 0.7404 | 0.7500 | `[[556, 58], [61, 174]]` |
| `0.45` | 0.8846 | 0.8780 | **0.8243** | **0.8455** | 0.9593 | 0.6894 | 0.8663 | `[[589, 25], [73, 162]]` |
| **`0.50` (Current)** | **0.8857** | **0.8952** | 0.8133 | **0.8422** | **0.9756** | 0.6511 | **0.9107** | `[[599, 15], [82, 153]]` |
| `0.55` | 0.8751 | 0.8955 | 0.7889 | 0.8223 | 0.9821 | 0.5957 | 0.9272 | `[[603, 11], [95, 140]]` |

## 3. Trade-Off Analysis & Recommendation

- **At `0.50` (Current Selected Default)**: Achieves highest OOF Accuracy (`0.8857`), highest Correct Recall (`0.9756`), highest Incorrect Precision (`0.9107`), and only `15` false alarms out of `614` Correct recordings, with Macro-F1 `0.8422` and Incorrect Recall `0.6511`.
- **At `0.45`**: Marginally increases OOF Macro-F1 by `+0.0033` (`0.8455`) and catches `9` more Incorrect recordings (`162` vs `153`, Incorrect Recall `0.6894`), at the cost of `10` additional Correct false alarms (`25` vs `15`, Correct Recall `0.9593`).
- **At `0.35`–`0.40`**: Increases Incorrect Recall to `0.7404–0.8340`, but degrades Correct Precision/Recall (`58–96` false alarms) and lowers Macro-F1.
- **Recommendation**: **Keep `0.50` unchanged** to avoid overfitting a `+0.0033` Macro-F1 difference to 20 subjects, unless you explicitly prefer `0.45` for slightly higher Incorrect sensitivity before Stage 8.
