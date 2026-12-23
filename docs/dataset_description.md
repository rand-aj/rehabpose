# Dataset Description

## 1. IntelliRehabDS (IRDS) — 3D Machine Learning Track

- **Reference:** Miron et al. (2021), *IntelliRehabDS (IRDS)—A dataset of physical rehabilitation movements*, Data, 6(5), 46. ([DOI: 10.3390/data6050046](https://doi.org/10.3390/data6050046) | [Zenodo: 10.5281/zenodo.4610859](https://doi.org/10.5281/zenodo.4610859))
- **Capture Modality:** Microsoft Kinect v2 sensor providing 3D body joint coordinates `(X, Y, Z)` across **25 skeletal landmarks** (`SkeletonData/SkeletonData/Simplified`), paired with expert-annotated movement quality labels.
- **Participants (Verified 29-Subject Cohort):** **29 participants** (`14` healthy: `101–107`, `301–307`; `15` patients: `201, 203–207, 209–217`). Subject `202` is excluded because it contains `2` exceptional (`label=3`) records and only `1` remaining valid (`Incorrect`) record.

### Selected Movement Series & Class Distribution (`Ex 0–3`, 29 Subjects)

Four movement series corresponding to the two target flexion exercises are used, totaling **1,228 usable labeled records** after excluding the `2` exceptional (`label=3`) records and subject `202`'s single remaining record:

| Exercise | Ex ID | Side | Usable Records |
| :--- | :---: | :--- | :---: |
| **Elbow Flexion** | `0` | Right Arm | 258 |
| **Elbow Flexion** | `1` | Left Arm | 279 |
| **Shoulder Flexion** | `2` | Right Arm | 375 *(1 `label=3` excl.)* |
| **Shoulder Flexion** | `3` | Left Arm | 316 *(1 `label=3` + 1 subj `202` excl.)* |
| **Grand Total (Usable)** | `0–3` | **All** | **1,228** *(888 Correct, 340 Incorrect)* |

- **Binary Classification Only:** IntelliRehabDS contains **no `Incomplete` class records**. Therefore, the Random Forest model is trained strictly as a binary classifier (`Correct` vs. `Incorrect`).

### Subject-Based Train / Test Split (`20` Train / `9` Test)

To prevent data leakage across repetitions from the same individual, the 29 participants are split strictly at the participant level (zero overlap), stratified across healthy (`10` train / `4` test) and patient (`10` train / `5` test) groups:

| Split | Participants | Usable Records | Correct | Incorrect |
| :--- | :---: | :---: | :---: | :---: |
| **Training Set** | 20 | **829** | 610 (73.58%) | 219 (26.42%) |
| **Testing Set** | 9 | **399** | 278 (69.67%) | 121 (30.33%) |
| **Total** | **29** | **1,228** | **888 (72.31%)** | **340 (27.69%)** |

Within the Training Set, **GroupKFold (5-fold)** cross-validation (grouped by participant `subject_id`) is used exclusively for hyperparameter tuning. Exact participant IDs and metrics are recorded in `models/random_forest/metadata/model_metadata.json`.

---

## 2. Live Experimental Dataset — 2D Camera Track

> **Plan B Status:** Live data collection with 20 adult volunteers (100 repetitions) and blind physiotherapist labeling is **deferred pending ethics committee and institutional approvals**. In the current deliverable, the 2D MediaPipe prototype is verified via synthetic technical benchmarks (`Server/benchmark_2d.py`) and non-clinical developer camera sessions.

- **Planned Protocol (Upon Approval):** 20 adult volunteers (`>= 18` years old: 10 healthy, 10 with movement limitations assessed by a physiotherapist), each performing 5 repetitions of their chosen flexion exercise (`elbow_flexion` or `shoulder_flexion`), independently annotated in real time by a blinded physiotherapist (`Correct`, `Incorrect`, `Incomplete`).
- **Privacy:** No raw camera video or images are recorded or stored. Only 2D landmark coordinates (`33` points), computed kinematic features, repetition counts, and anonymized evaluation results are processed in memory (`RAM`).
