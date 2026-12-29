# Pre-Stage 8 Technical Audit (Read-Only)

**Audit Scope**: Stages 1 through 7 of the REHABPOSE IntelliRehabDS Random Forest pipeline.  
**Audit Mode**: Strictly read-only. No existing files were modified, no models were retrained, and no new test-set metrics were computed.

---

## 1. Executive Summary

The Random Forest workflow from Stage 1 through Stage 7 is **methodologically sound, reproducible, and free of subject or preprocessing leakage**. All 29 approved subjects (1,228 recordings: 849 train / 379 test) are strictly separated at the `SubjectID` level with zero overlap, `kinematic_v1` (80 features) is extracted per recording without global dataset statistics or MediaPipe 2D mixing, and Stage 7 hyperparameter selection (`exp07_bal_d15_l3`) was performed exclusively on the 20 training subjects via 5-fold `StratifiedGroupKFold`.

Two important scientific/contextual caveats remain:
1. **Cohort/Class Confounding**: `338` of `340` eligible Incorrect recordings belong to the `2xx` cohort, while `1xx` and `3xx` subjects are almost exclusively Correct.
2. **Prior Stage 6 Baseline Test Exposure**: The Stage 6 unweighted baseline (`models/baseline_model.joblib`) was evaluated once on the frozen 9-subject test set as required by Stage 6; Stage 7 tuning never loaded or used test data, and Stage 8 must transparently disclose the prior Stage 6 evaluation.

**Overall Recommendation**: **READY FOR STAGE 8**

---

## 2. Audit Checklist

| Area | Check | Status | Evidence Summary |
|---|---|---|---|
| **1. Dataset & Split** | 29 subjects, Subject `202` excluded | **PASS** | `splits/irds_split.json` (`20` train, `9` test, `202` documented in `excluded_subjects`). |
| **1. Dataset & Split** | Zero subject overlap; 1,228 recordings (849 / 379) | **PASS** | Verified by `splits/split_validation.py` (`ALL SPLIT VALIDATION CHECKS PASSED!`). |
| **1. Dataset & Split** | Gestures `0–3` & Labels `1–2` only (`Label=3` excluded) | **PASS** | `dataset_audit/stage2_filter_audit.py`, `dataset_audit/filtering_exclusions.csv` (`1,360` excluded). |
| **1. Dataset & Split** | Split frozen since Stage 3 | **PASS** | `splits/irds_split.json` mtime `22:42:41` precedes Stage 6 (`22:50:37`) and Stage 7 (`22:53:40`). |
| **2. Feature Extraction** | Only `kinematic_v1` (80 features); no raw-coord baseline | **PASS** | `feature_extraction/extract_features.py:L39-59`, `data/processed/kinematic_v1_metadata.json`. |
| **2. Feature Extraction** | Per-recording independent; no global stats or label leakage | **PASS** | `extract_recording_features()` (`L95-189`) reads one `.txt` file at a time; `Label`/`SubjectID`/`Posture` excluded. |
| **2. Feature Extraction** | No MediaPipe 2D mixing; no fabricated FPS/duration | **PASS** | `Select-String` for `mediapipe` across all pipeline `.py` files returned `0` matches; temporal features are `deg/frame` and `deg/frame²`. |
| **2. Feature Extraction** | Untracked `(0,0,0)` & zero-norm guards; 0 NaN/Inf | **PASS** | `is_valid_pt()` (`L62-63`), `angle_between()` (`L66-73`); verified `0` NaN/Inf in train (`849×80`) and test (`379×80`) feature matrices. |
| **2. Feature Extraction** | Identical train/test feature columns & order | **PASS** | Verified `tr_cols == te_cols` (`87` cols: `7` metadata + `80` `kinematic_v1` features). |
| **3. Preprocessing** | Leakage-free CV preprocessing verified in Stage 5 | **PASS** | `preprocessing/preprocess_pipeline.py:L61-65` fits `SimpleImputer` + `StandardScaler` inside each training fold only. |
| **3. Preprocessing** | Omission of scaler/imputer in Stage 6/7 justified | **PASS** | Random Forest is invariant to monotonic feature scaling, and `0` NaN/Inf values were verified in `train_kinematic_v1.csv` and `test_kinematic_v1.csv`. |
| **4. Cross-Validation** | 5-fold `StratifiedGroupKFold` grouped by `SubjectID` | **PASS** | `preprocessing/preprocess_pipeline.py:L52-59`, `tuning/tune_random_forest.py:L93-99`. |
| **4. Cross-Validation** | Zero fold subject overlap; both classes in all val folds | **PASS** | `preprocessing/cv_folds_report.json` (`all_folds_have_both_classes: true`, `subject_overlap: 0`). |
| **4. Cross-Validation** | OOF predictions generated strictly out-of-fold | **PASS** | `tuning/tune_random_forest.py:L109-121` assigns `oof_preds[va_idx]` from `clf.fit(X[tr_idx], y[tr_idx])`. |
| **5. Stage 7 Tuning** | Training-only (`20` subjects, `n=849`); no test data loaded | **PASS** | `tuning/tune_random_forest.py:L24,30-42` loads `TRAIN_CSV` only (`TEST_CSV` is absent from file). |
| **5. Stage 7 Tuning** | `exp07_bal_d15_l3` params & metrics match artifacts | **PASS** | Verified exact match across `selected_model_config.json`, `tuning_results.json`, `hyperparameter_experiments.csv`. |
| **5. Stage 7 Tuning** | OOF threshold table used `exp02_balanced` (not `exp07`) | **WARNING** | `tune_random_forest.py:L164-168` ran threshold sweep on `ranked[0]` (`exp02_balanced`); both use `0.50`, so selection is unaffected. |
| **5. Stage 7 Tuning** | Stage 6 baseline artifacts unchanged | **PASS** | `baseline_model.joblib` and `baseline_metrics.json` mtime (`22:50:37`) precedes Stage 7 (`22:53:40`). |
| **6. Bias & Limitations** | Cohort/class confounding & non-clinical scope documented | **PASS** | Verified `338/340` Incorrect in `2xx`; documented in `baseline_report.md`, `stage7_report.md`. |
| **7. Test Exposure** | Stage 6 test evaluation disclosed; Stage 7 untouched | **PASS** | `baseline_report.md` & `stage7_report.md` separate CV from Stage 6 test; Stage 8 must disclose Stage 6 baseline test exposure. |

---

## 3. Detailed Verification & Code Evidence

### 3.1 Dataset and Split Integrity
- **Source Artifacts**: `splits/irds_split.json`, `splits/train_manifest.csv`, `splits/test_manifest.csv`, `data/filtered_dataset_manifest.csv`, `dataset_audit/filtering_exclusions.csv`.
- **Verification**: Running `splits/split_validation.py` confirmed `20` train subjects, `9` test subjects, `0` overlap, Subject `202` excluded, and `1,228` eligible recordings (`849` train + `379` test) assigned exactly once. `dataset_audit/stage2_filter_audit.py` excluded `1,358` non-target gesture (`4–8`) recordings and `2` `Label=3` (Exceptional) recordings (`1,360` total).
- **Timestamp Integrity**: `splits/irds_split.json` (`22:42:41`) was not modified after Stage 3.

### 3.2 Feature Extraction Audit
- **Source Code**: `feature_extraction/extract_features.py`
  - `build_feature_names()` (`L39-55`) defines exactly `80` features (`kinematic_v1`): `20` joint angles/ROM, `20` trunk-normalized distances, `16` per-frame temporal/smoothness (`deg/frame`, `deg/frame²`), `20` trunk/shoulder compensation, and `4` `GestureID` one-hot indicators.
  - `extract_recording_features()` (`L95-189`) processes each `.txt` file independently in original frame order without resampling, padding, truncation, or global dataset statistics.
  - `process_manifest()` (`L192-203`) writes `7` metadata columns (`SubjectID, GestureID, Label, LabelName, Posture, Filename, FrameCount`) followed by the `80` features; `Label`, `SubjectID`, and `Posture` are never passed as features.
  - Edge-case safety: `is_valid_pt()` (`L62-63`) filters `(0, 0, 0)` (`NotTracked`) joints, and `angle_between()` (`L66-73`) guards `nu < 1e-6 or nv < 1e-6`.
- **Schema & Integrity**: Read-only CSV check confirmed identical column names and order (`tr_cols == te_cols`, `87` columns total) and `0` `NaN`/`Inf` values in `train_kinematic_v1.csv` (`849×80`) and `test_kinematic_v1.csv` (`379×80` features).

### 3.3 Preprocessing & Data Leakage Audit
- **Source Code**: `preprocessing/preprocess_pipeline.py`
  - `build_preprocessing_pipeline()` (`L23-28`) wraps `SimpleImputer(strategy="median")` + `StandardScaler()` in a `sklearn.pipeline.Pipeline`.
  - Inside `main()` (`L61-65`), `pipe.fit_transform(X_train[tr_idx])` is fitted strictly on each training fold before `pipe.transform(X_train[va_idx])`.
- **Omission in Stage 6 & 7**: `training/train_random_forest.py` and `tuning/tune_random_forest.py` omit scaling and imputation. This is justified because Random Forest splits are invariant to monotonic scaling and `0` missing/infinite values exist in `kinematic_v1`.

### 3.4 Cross-Validation & Stage 7 Tuning Audit
- **Source Code**: `tuning/tune_random_forest.py`
  - Loads only `TRAIN_CSV` (`L24, L30-42`; `TEST_CSV` is never referenced).
  - Uses `StratifiedGroupKFold(n_splits=5)` (`L94`) grouped by `SubjectID` with explicit zero-overlap assertion (`L98-99`).
  - All 18 candidate configs (`L57-83`) are evaluated on identical folds; `oof_preds[va_idx]` (`L118`) is strictly out-of-fold.
- **Metrics Verification (`tuning/tuning_results.json` & `tuning/selected_model_config.json`)**:
  - Selected `exp07_bal_d15_l3` (`n_estimators=200, max_depth=15, min_samples_split=2, min_samples_leaf=3, max_features="sqrt", class_weight="balanced", random_state=42, n_jobs=-1`, threshold `0.50`):
    - OOF Accuracy = `0.8857`, OOF Macro-F1 = `0.8422`, Correct Recall = `0.9756`, Incorrect Recall = `0.6511` (`[[599, 15], [82, 153]]`).
    - Fold Macro-F1 Mean ± Std = `0.8364 ± 0.0720`, Fold Incorrect Recall Mean ± Std = `0.6518 ± 0.1545`.
  - Compared to Stage 6 baseline (`exp01_baseline_unweighted`: OOF Macro-F1 `0.7966`, Fold Macro-F1 `0.8017 ± 0.1046`, Incorrect Recall `0.5319`), `exp07_bal_d15_l3` improves OOF Macro-F1 by `+0.0456`, Incorrect Recall by `+0.1192`, and reduces fold Macro-F1 std from `0.1046` to `0.0720`.

### 3.5 Dataset Bias, Limitations & Test Exposure
- **Cohort Confounding**: Verified in `data/filtered_dataset_manifest.csv` (excluding `202`): `338` of `340` (`99.41%`) Incorrect recordings come from `2xx` subjects, while `13` of `14` `1xx`/`3xx` subjects have `0` Incorrect recordings (`105` has `2`). Subject-based splitting prevents subject-identity leakage but cannot eliminate cohort/class confounding.
- **Prior Test Exposure**: Stage 6 baseline (`models/baseline_model.joblib`) was evaluated once on the frozen 9-subject test set (`training/baseline_metrics.json`). Stage 7 never accessed test data. Stage 8 must explicitly disclose this prior Stage 6 baseline evaluation.

---

## 4. Minor Warnings & Non-Blocking Notes

1. **Minor (`WARNING`) — Threshold Sweep Target in `tuning/tune_random_forest.py`**: Lines `164-168` ran the OOF threshold sweep (`0.35–0.55`) on `ranked[0]` (`exp02_balanced`, Fold Macro-F1 `0.8400`) rather than `exp07_bal_d15_l3` (`0.8364`). Because both configurations use the default `0.50` threshold, this does not affect the selected `exp07_bal_d15_l3` model. *(Optional low-priority fix after Stage 8 if desired.)*
2. **Informational — Master Prompt Part 6 (`analysis/` EDA plots)**: Separate `analysis/` markdown/plots from Part 6 of the master prompt were not generated as a standalone stage, though the underlying distributions were audited in Stages 1–3 (`dataset_audit/` and `splits/`).

---

## 5. Final Recommendation

**READY FOR STAGE 8** — No blocking implementation errors or leakage issues were found. Proceed to Stage 8 (Final Evaluation of `exp07_bal_d15_l3` on the 9 frozen test subjects) upon explicit user approval, with transparent disclosure of the prior Stage 6 baseline test evaluation and cohort/class confounding limitations.
