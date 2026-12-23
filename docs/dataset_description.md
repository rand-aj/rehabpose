# Dataset Description

## 1. IntelliRehabDS (IRDS) — 3D Machine Learning Track

- **Reference:** Miron et al. (2021), *IntelliRehabDS (IRDS)—A dataset of physical rehabilitation movements*, Data, 6(5), 46. ([DOI: 10.3390/data6050046](https://doi.org/10.3390/data6050046) | [Zenodo: 10.5281/zenodo.4610859](https://doi.org/10.5281/zenodo.4610859))
- **Capture Modality:** Microsoft Kinect v2 sensor providing 3D body joint coordinates `(X, Y, Z)` across **25 skeletal landmarks** (`SkeletonData/SkeletonData/Simplified`), paired with expert-annotated movement quality labels.
- **Participants (Verified Inventory):** **30 total participants** in the full Zenodo `Simplified` release (compared to the 29-participant / 1,199-record initial proposal estimate).

### Selected Movement Series & Class Distribution (`Ex 0–3`)

Four movement series corresponding to the two target flexion exercises are used, totaling **1,231 raw records**:

| Exercise | Ex ID | Side | Correct (`label=1`) | Incorrect (`label=2`) | Exceptional (`label=3`) | Total |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **Elbow Flexion** | `0` | Right Arm | 213 | 45 | 0 | 258 |
| **Elbow Flexion** | `1` | Left Arm | 234 | 45 | 0 | 279 |
| *Elbow Flexion Subtotal* | `0, 1` | *Both* | *447* | *90* | *0* | *537* |
| **Shoulder Flexion** | `2` | Right Arm | 229 | 146 | 1 | 376 |
| **Shoulder Flexion** | `3` | Left Arm | 212 | 105 | 1 | 318 |
| *Shoulder Flexion Subtotal* | `2, 3` | *Both* | *441* | *251* | *2* | *694* |
| **Grand Total (Raw)** | `0–3` | **All** | **888** | **341** | **2** | **1,231** |

- **Usable Records:** The 2 exceptional/ambiguous (`label=3`) records are excluded, leaving **1,229 labeled records** (`888 Correct`, `341 Incorrect`).
- **Binary Classification Only:** IntelliRehabDS contains **no `Incomplete` class records**. Therefore, the Random Forest model is trained strictly as a binary classifier (`Correct` vs. `Incorrect`).

### Subject-Based Train / Test Split

To prevent data leakage across repetitions from the same individual, the 30 participants are split strictly at the participant level (zero overlap):

| Split | Participants | Usable Records | Correct | Incorrect |
| :--- | :---: | :---: | :---: | :---: |
| **Training Set** | 20 | **921** | 624 (67.75%) | 297 (32.25%) |
| **Testing Set** | 10 | **308** | 264 (85.71%) | 44 (14.29%) |
| **Total** | **30** | **1,229** | **888** | **341** |

Within the Training Set, **GroupKFold (5-fold)** cross-validation (grouped by participant `subject_id`) is used exclusively for hyperparameter tuning. Exact participant IDs and metrics are recorded in `models/random_forest/metadata/model_metadata.json`.

---

## 2. Live Experimental Dataset — 2D Camera Track

> **Plan B Status:** Live data collection with 20 adult volunteers (100 repetitions) and blind physiotherapist labeling is **deferred pending ethics committee and institutional approvals**. In the current deliverable, the 2D MediaPipe prototype is verified via synthetic technical benchmarks (`Server/benchmark_2d.py`) and non-clinical developer camera sessions.

- **Planned Protocol (Upon Approval):** 20 adult volunteers (`>= 18` years old: 10 healthy, 10 with movement limitations assessed by a physiotherapist), each performing 5 repetitions of their chosen flexion exercise (`elbow_flexion` or `shoulder_flexion`), independently annotated in real time by a blinded physiotherapist (`Correct`, `Incorrect`, `Incomplete`).
- **Privacy:** No raw camera video or images are recorded or stored. Only 2D landmark coordinates (`33` points), computed kinematic features, repetition counts, and anonymized evaluation results are processed in memory (`RAM`).
