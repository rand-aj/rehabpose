# Stage 8 Final Evaluation Report — `exp07_bal_d15_l3`

Model artifact: [final_model.joblib](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_model.joblib)  
Metrics JSON: [final_metrics.json](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_metrics.json)  
Classification Report: [final_classification_report.txt](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_classification_report.txt)  
Confusion Matrix: [final_confusion_matrix.png](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_confusion_matrix.png)

## 1. Frozen Model & Methodological Disclosure

- **Selected Configuration**: `exp07_bal_d15_l3` (`n_estimators=200, max_depth=15, min_samples_split=2, min_samples_leaf=3, max_features="sqrt", class_weight="balanced", random_state=42, n_jobs=-1`), decision threshold `0.50` on `P(Incorrect)`.
- **Features**: `80` `kinematic_v1` features (IntelliRehabDS Kinect 3D only; no MediaPipe 2D data; no metadata features).
- **Disclosure**: The Stage 6 unweighted baseline was previously evaluated once on this frozen 9-subject test set. Stage 7 hyperparameter tuning and threshold verification used **only** the 20 training subjects (`n=849`). The frozen 9-subject test set (`n=379`) was not used to select the final model or threshold.

## 2. Final Frozen Test Set Results (`n = 379`, 9 Test Subjects)

| Metric | Train Resubstitution (`n=849`) | Internal 5-Fold CV (`n=849`) | Stage 6 Baseline Test (`n=379`) | **Stage 8 Final Test (`n=379`)** |
|---|---:|---:|---:|---:|
| **Accuracy** | 0.9941 | 0.8857 | 0.8865 | **0.9103** |
| **Macro Precision** | 0.9908 | 0.8952 | 0.8720 | **0.8851** |
| **Macro Recall** | 0.9946 | 0.8133 | 0.8364 | **0.8939** |
| **Macro-F1** | 0.9927 | 0.8422 | 0.8516 | **0.8893** |
| **Weighted-F1** | 0.9941 | — | — | **0.9108** |
| **Correct (`1`) Precision / Recall / F1** | 0.9984 / 0.9935 / 0.9959 | Recall: 0.9756 | Recall: 0.9489 | **0.9444 / 0.9307 / 0.9375** |
| **Incorrect (`2`) Precision / Recall / F1** | 0.9832 / 0.9957 / 0.9894 | Recall: 0.6511 | Recall: 0.7238 | **0.8257 / 0.8571 / 0.8411** |

### Confusion Matrix Breakdown (`[[Correct→Correct, Correct→Incorrect], [Incorrect→Correct, Incorrect→Incorrect]]`)
- **Matrix**: `[[255, 19], [15, 90]]`
- **Correctly classified**: `345` / `379` (`255` Correct→Correct + `90` Incorrect→Incorrect)
- **Incorrectly classified**: `34` / `379`
  - **False Positives (Correct → Incorrect)**: `19`
  - **False Negatives (Incorrect → Correct)**: `15`

## 3. Scientific Limitations & Scope

1. **Cohort/Class Confounding**: `338` of `340` eligible Incorrect recordings belong to the `2xx` cohort. Subject-based splitting prevents direct subject-identity leakage across train and test, but does not eliminate cohort/class confounding.
2. **Non-Clinical Scope**: These metrics represent technical classification performance on IntelliRehabDS Kinect 3D data only, not clinical validation, medical diagnosis, or treatment effectiveness.
