# Stage 5 Report — `kinematic_v1` Feature Extraction & Leakage-Free Preprocessing

## 1. Methodological Scope

- **Feature Representation**: **ONLY `kinematic_v1` (80 features)** is implemented (`raw_coord_baseline` is excluded per methodological decision).
- **Pipeline Isolation**: Features are computed strictly from IntelliRehabDS Kinect 3D (`Simplified/*.txt`). No MediaPipe 2D data is used.
- **No Resampling/Padding**: All original valid frames per recording are used; `(0, 0, 0)` (`NotTracked`) frames and `< 1e-6` bone vectors are guarded per feature.
- **No Clinical Thresholds / No Frame Rate**: Only mathematical 3D angles, ROM, trunk-normalized distances, per-frame angular changes (`deg/frame`, `deg/frame²`), trunk/shoulder compensation indicators, and `GestureID` one-hot encoding are included.

## 2. Extraction Verification (`extract_features.py`)

Script: [extract_features.py](file:///c:/Users/rand/Desktop/rehabpose/feature_extraction/extract_features.py)

| Output File | Samples | Features | Metadata Columns | NaN / Inf |
|---|---:|---:|---|---:|
| [train_kinematic_v1.csv](file:///c:/Users/rand/Desktop/rehabpose/data/processed/train_kinematic_v1.csv) | 849 | 80 | `SubjectID, GestureID, Label, LabelName, Posture, Filename, FrameCount` | 0 / 0 |
| [test_kinematic_v1.csv](file:///c:/Users/rand/Desktop/rehabpose/data/processed/test_kinematic_v1.csv) | 379 | 80 | `SubjectID, GestureID, Label, LabelName, Posture, Filename, FrameCount` | 0 / 0 |

## 3. Leakage-Free Preprocessing & Internal CV Verification

Script: [preprocess_pipeline.py](file:///c:/Users/rand/Desktop/rehabpose/preprocessing/preprocess_pipeline.py)  
Folds report: [cv_folds_report.json](file:///c:/Users/rand/Desktop/rehabpose/preprocessing/cv_folds_report.json)

- **Pipeline**: `sklearn.pipeline.Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])`
- **Leakage Prevention**: Preprocessing is fitted **only** on the 20 training subjects (and separately inside each CV fold's training split). Test data (`test_kinematic_v1.csv`) was **not** read or used during preprocessing verification.
- **Internal Validation (`StratifiedGroupKFold(n_splits=5)`)**:
  - **Fold 1**: Val subjects `106, 204, 210` — `198` samples (`104` Correct, `94` Incorrect), `0` overlap
  - **Fold 2**: Val subjects `101, 107, 206, 209` — `181` samples (`145` Correct, `36` Incorrect), `0` overlap
  - **Fold 3**: Val subjects `105, 212, 213, 301` — `147` samples (`131` Correct, `16` Incorrect), `0` overlap
  - **Fold 4**: Val subjects `104, 207, 217, 303, 304` — `181` samples (`124` Correct, `57` Incorrect), `0` overlap
  - **Fold 5**: Val subjects `203, 205, 305, 306` — `142` samples (`110` Correct, `32` Incorrect), `0` overlap
  - **All 5 validation folds contain both classes** and **0 subject overlap**.

## 4. Stage 5 Status
**PASSED** — No Random Forest model has been trained or evaluated. Ready for **Stage 6** upon approval.
