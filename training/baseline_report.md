# Stage 6 Report — First Random Forest Baseline (`kinematic_v1`)

Script: [train_random_forest.py](file:///c:/Users/rand/Desktop/rehabpose/training/train_random_forest.py)  
Model artifact: [baseline_model.joblib](file:///c:/Users/rand/Desktop/rehabpose/models/baseline_model.joblib)  
Metrics JSON: [baseline_metrics.json](file:///c:/Users/rand/Desktop/rehabpose/training/baseline_metrics.json)  
Confusion Matrix: [baseline_confusion_matrix.png](file:///c:/Users/rand/Desktop/rehabpose/training/baseline_confusion_matrix.png)

## 1. Experimental Configuration

- **Feature Set**: `kinematic_v1` (`80` features, IntelliRehabDS Kinect 3D only; no raw-coordinate baseline, no MediaPipe 2D data).
- **Split Reference**: [irds_split.json](file:///c:/Users/rand/Desktop/rehabpose/splits/irds_split.json) (`20` train subjects / `849` recordings; `9` test subjects / `379` recordings; Subject `202` excluded).
- **Preprocessing**: None applied (`StandardScaler` and `SimpleImputer` omitted because Random Forest is scale-invariant and Stage 5 verified `0` NaN/Inf values).
- **Model Parameters**: `RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1, class_weight=None)` (unweighted, untuned first baseline).
- **Software Versions**: Python `3.13.17`, `scikit-learn 1.9.1`, `numpy 2.5.5`, `joblib 1.6.0` on `Windows-11-10.0.26300-SP0`.

## 2. Internal Validation Results (5-Fold `StratifiedGroupKFold`, 20 Train Subjects Only, `n = 849`)

Zero subject overlap verified across all 5 folds.

| Metric | OOF Aggregated | Fold Mean ± Std |
|---|---:|---:|
| **Accuracy** | 0.8622 | 0.8732 ± 0.0972 |
| **Macro Precision** | 0.8968 | 0.8943 ± 0.0670 |
| **Macro Recall** | 0.7603 | 0.7769 ± 0.1040 |
| **Macro-F1** | **0.7966** | **0.8017 ± 0.1046** |
| **Correct (`1`) Precision / Recall / F1** | 0.8466 / 0.9886 / 0.9121 | Recall: 0.9883 ± 0.0096 |
| **Incorrect (`2`) Precision / Recall / F1** | 0.9470 / **0.5319** / 0.6812 | Recall: **0.5654 ± 0.2007** |

**OOF Confusion Matrix** (`[[CC, CI], [IC, II]]`): `[[607, 7], [110, 125]]`  
(`607` Correct→Correct, `7` Correct→Incorrect, **`110` Incorrect→Correct**, `125` Incorrect→Incorrect).

## 3. Frozen Test Set Evaluation (9 Test Subjects, `n = 379`, Evaluated Once)

| Metric | Test Value |
|---|---:|
| **Accuracy** | 0.8865 |
| **Macro Precision** | 0.8720 |
| **Macro Recall** | 0.8364 |
| **Macro-F1** | **0.8516** |
| **Correct (`1`) Precision / Recall / F1** | 0.8997 / 0.9489 / 0.9236 |
| **Incorrect (`2`) Precision / Recall / F1** | 0.8444 / **0.7238** / 0.7795 |

**Test Confusion Matrix** (`[[CC, CI], [IC, II]]`): `[[260, 14], [29, 76]]`  
(`260` Correct→Correct, `14` Correct→Incorrect, `29` Incorrect→Correct, `76` Incorrect→Incorrect).

*(Note: Training resubstitution Accuracy/Macro-F1 is `1.0000`, indicating unregularized trees memorize training recordings.)*

## 4. Scientific Limitations & Honest Interpretation

1. **Weak Incorrect Detection in Internal CV**: Without class weighting or depth regularization, the baseline achieves `0.9886` Correct recall but only **`0.5319` Incorrect recall** in 5-fold OOF CV (`110/235` Incorrect recordings missed), with high inter-subject variance (`0.3936` in Fold 1 vs `0.9375` in Fold 5).
2. **Cohort / Class Confounding**: Nearly all Incorrect recordings come from `2xx` subjects, whereas `1xx`/`3xx` subjects are almost exclusively Correct. High overall Accuracy (`0.8622` CV / `0.8865` Test) is partly driven by the `72.3%` Correct majority class.
3. **No Clinical Claims**: This baseline is a technical benchmark on IntelliRehabDS Kinect 3D data only; it does not establish clinical effectiveness or generalization to unseen clinical populations.

## 5. Stage 6 Status
**PASSED** — First baseline trained, validated internally, and evaluated once on the frozen test set without leakage or tuning. Ready for **Stage 7** upon approval.
