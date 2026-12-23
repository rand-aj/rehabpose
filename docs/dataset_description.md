# Dataset Description

## 1. IntelliRehabDS (IRDS) — Machine Learning Track

- **Reference:** Miron et al. (2021), *IntelliRehabDS (IRDS)—A dataset of physical rehabilitation movements*, Data, 6(5), 46. ([DOI: 10.3390/data6050046](https://doi.org/10.3390/data6050046) | [Zenodo: 10.5281/zenodo.4610859](https://doi.org/10.5281/zenodo.4610859))
- **Capture Modality:** Microsoft Kinect v2 sensor providing 3D body joint coordinates `(X, Y, Z)` across **25 skeletal landmarks**, paired with expert-annotated movement quality labels.
- **Participants:** **29 eligible participants** (14 healthy individuals, 15 patients; Subject `202` excluded as detailed below).

### Selected Movement Series & Class Distribution

Four movement series corresponding to the two target exercises (`Gestures 0–3`) are used. Across all 30 original subjects there are **1,231 raw target records**; after excluding **2** exceptional/ambiguous (`Label=3`) records and Subject `202` (which had 3 raw target records: those 2 exceptional `Label=3` records plus 1 single usable `Label=2` record), **29 eligible participants** and **1,228 usable records** (`888 Correct`, `340 Incorrect`) remain:

| Exercise | Side | Correct | Incorrect | Exceptional / Ambiguous | Total |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Elbow Flexion** | Left Arm (`Gesture 0`) | 213 | 45 | 0 | 258 |
| **Elbow Flexion** | Right Arm (`Gesture 1`) | 234 | 45 | 0 | 279 |
| *Elbow Flexion Subtotal* | *Both* | *447* | *90* | *0* | *537* |
| **Shoulder Flexion** | Left Arm (`Gesture 2`) | 229 | 146 | 0 | 375 |
| **Shoulder Flexion** | Right Arm (`Gesture 3`) | 212 | 104 | 0 | 316 |
| *Shoulder Flexion Subtotal* | *Both* | *441* | *250* | *0* | *691* |
| **Grand Total (29 Eligible Subjects)** | **All** | **888** | **340** | **0** | **1,228** |

- **Subject `202` Exclusion:** Subject `202` contained only 3 raw target records (2 exceptional/ambiguous `Label=3` records and 1 single usable `Label=2` record in `Gesture 3`, with `0` Correct records and `0` records in `Gestures 0–2`). Excluding Subject `202` preserves the fixed **20/9 (29-participant)** split (`1,229` usable records across 30 subjects -> **1,228** usable records across 29 subjects).
- **Binary Classification Only:** IntelliRehabDS contains **no `Incomplete` class records**. Therefore, the Random Forest model is trained strictly as a binary classifier (`Correct` vs. `Incorrect`).

### Subject-Based Train / Test Split

To prevent data leakage across repetitions from the same individual, the 29 eligible participants are split strictly at the participant level (`splits/irds_split.json`, seed `42`, zero overlap):

| Split | Participants | Usable Records | Correct | Incorrect |
| :--- | :---: | :---: | :---: | :---: |
| **Training Set** | 20 | **849** | 614 (72.32%) | 235 (27.68%) |
| **Testing Set** | 9 | **379** | 274 (72.30%) | 105 (27.70%) |
| **Total** | **29** | **1,228** | **888 (72.31%)** | **340 (27.69%)** |

Within the Training Set, 5-fold **`StratifiedGroupKFold`** cross-validation (grouped by `SubjectID`) is used for preprocessing, feature validation, and hyperparameter tuning.

---

## 2. Live Experimental Dataset — Camera Track

- **Participants:** **20 adult volunteers** ($\ge 18$ years old):
  - **10 healthy participants**
  - **10 participants with movement limitations** (assessed by a physiotherapist for safe participation)
- **Protocol:** Each participant freely selects **one** of the two exercises (Elbow Flexion or Shoulder Flexion) and performs **5 repetitions**, yielding **100 core repetitions** in total.
- **Ground Truth Labels:** Independently annotated in real time by a physiotherapist (blinded to system outputs) as `Correct`, `Incorrect`, or `Incomplete`.
- **Privacy:** No raw camera video or images are recorded or stored. Only 2D landmark coordinates, computed kinematic features, repetition counts, and anonymized evaluation results are logged for research analysis.
