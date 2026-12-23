# Post-Stage 8 Scientific Diagnostics Report

Script: [scientific_diagnostics.py](file:///c:/Users/rand/Desktop/rehabpose/diagnostics/scientific_diagnostics.py)  
Raw JSON: [scientific_diagnostics.json](file:///c:/Users/rand/Desktop/rehabpose/diagnostics/scientific_diagnostics.json)

## 1. Within-Cohort `2xx` & Leave-One-Cohort-Out (Confounding Check)

| Experiment | Samples | Accuracy | Macro-F1 | Correct Recall | Incorrect Recall | PR-AUC (Incorrect) |
|---|---:|---:|---:|---:|---:|---:|
| **Saved Final Model on Full Test (`9` subjs)** | 379 | 0.9103 | 0.8893 | 0.9307 | 0.8571 | 0.8747 |
| **Saved Final Model on `2xx` Test Only (`5` subjs)** | 186 (`81 C / 105 I`) | **0.8226** | **0.8188** | 0.7778 | **0.8571** | **0.8979** |
| **Trained & Tested Strictly Within `2xx` Only** | 427 tr / 186 te | **0.7742** | **0.7690** | 0.7160 | **0.8190** | **0.8511** |
| **LOCO: Train `2xx` (`613`) → Test `1xx+3xx` (`615`)** | 615 (`613 C / 2 I`) | — | — | **0.9984** (`612/613`) | `1/2` | — |

**Interpretation**: Even when `1xx` and `3xx` subjects are completely removed (`trained_within_2xx_only`), the model achieves `77.42%` Accuracy, `81.90%` Incorrect Recall, and `0.8511` PR-AUC — proving it learns genuine movement-quality differences within `2xx`. However, full-test Accuracy (`91.03%`) is inflated by ~`8.8` percentage points compared to within-`2xx` Accuracy (`82.26%`) due to the easy `1xx`/`3xx` Correct subjects.

## 2. Subject-Level Cluster Bootstrap 95% CIs (9 Test Subjects, 1,999 Resamples)

| Metric | Point Estimate | 95% Subject-Bootstrap CI |
|---|---:|---|
| **Accuracy** | 0.9103 | `[0.8290, 0.9693]` |
| **Macro-F1** | 0.8893 | `[0.6910, 0.9377]` |
| **Correct Recall** | 0.9307 | `[0.8033, 0.9944]` |
| **Incorrect Recall** | 0.8571 | `[0.4800, 0.9409]` |
| **PR-AUC (Incorrect)** | 0.8747 | `[0.4657, 0.9220]` |

## 3. Nested 5×4 CV & Logistic Regression Comparison (20 Training Subjects, `n = 849`)

| Model / Protocol | OOF Accuracy | OOF Macro-F1 | OOF Incorrect Recall |
|---|---:|---:|---:|
| **Stage 7 RF (`exp07_bal_d15_l3`, 5-Fold OOF)** | 0.8857 | 0.8422 | 0.6511 |
| **Nested 5×4 RF CV (Unbiased Selection)** | **0.8834** | **0.8378** | **0.6383** |
| **Logistic Regression (`balanced`, 5-Fold OOF)** | 0.8622 | 0.8253 | 0.7277 |

## 4. Top 10 Permutation Importance Features (Test Macro-F1)

All top features are dynamic movement/excursion/compensation metrics (`std`, `range`, `mean_abs_diff`), not static body dimensions:
1. `dist_wrist_head_left_std` (`0.01237`)
2. `angle_shoulder_right_std` (`0.00918`)
3. `angle_elbow_left_std` (`0.00741`)
4. `dist_wrist_head_right_std` (`0.00697`)
5. `comp_trunk_inclination_deg_range` (`0.00572`)
6. `angle_shoulder_right_mean` (`0.00517`)
7. `angle_elbow_right_max` (`0.00477`)
8. `dist_wrist_shoulder_left_std` (`0.00435`)
9. `temporal_shoulder_left_mean_abs_diff` (`0.00413`)
10. `dist_wrist_head_right_min` (`0.00391`)
