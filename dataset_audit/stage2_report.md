# Stage 2 Report — Target Exercise Filtering & Subject/Class Distribution

## 1. Summary of Filtering
- **Original Dataset**: 2,589 recordings across 30 subjects (`Gestures 0–8`, `Labels 1–3`).
- **Target Gesture Filter (`0, 1, 2, 3`)**: Excluded 1,358 recordings from non-target gestures (`4–8`), leaving 1,231 recordings across 30 subjects.
- **Target Label Filter (`1=Correct, 2=Incorrect`)**: Excluded 2 `Label=3` (Exceptional) recordings (`202_18_2_1_3_stand.txt` and `202_18_3_2_3_stand.txt`).
- **Final Retained Target Dataset**: **1,229 recordings** across **30 subjects** (`888 Correct`, `341 Incorrect`).

## 2. Conflict Investigation: 30 Remaining Subjects vs. 20/9 (29-Subject) Requirement

The supervisor's specification requires a fixed **20 training / 9 test (29 subjects total)** split. However, after filtering the actual original dataset to Gestures `0–3` and Labels `1–2`, **30 subjects remain** (`101–107`, `201–207`, `209–217`, `301–307`).

### Evidence on the 30th Subject (`202`)
Inspection of [target_subject_class_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/target_subject_class_distribution.csv) and [filtering_exclusions.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/filtering_exclusions.csv) shows:
- Subject `202` has only **3 raw recordings** in target Gestures `0–3`:
  - 2 of them are `Label=3` (Exceptional) and are excluded by the label filter.
  - Only **1 usable recording** remains (`202_18_3_1_2_chair` / `stand`, specifically `GestureID=3`, `Label=2` Incorrect, `0` Correct recordings, and `0` recordings in Gestures `0, 1, 2`).
- Every other subject (`29` subjects) has between **16 and 135** usable recordings in Gestures `0–3`.
- Furthermore, the existing repository file [data/processed/irds_split.json](file:///c:/Users/rand/Desktop/rehabpose/data/processed/irds_split.json) explicitly documents excluding Subject `202` for this exact reason (`"Only 3 raw records in target gestures (2 exceptional/ambiguous, 1 single usable record); excluded to keep 29 participants."`).

### Feasibility of the 20/9 Split & Cohort/Class Limitations
- **If Subject `202` is excluded (requires explicit approval)**: **29 subjects** remain (`1,228` recordings: `888 Correct`, `340 Incorrect`). A 20/9 subject-based split is **feasible** and can represent both classes and all 4 target gestures in both sets.
- **Unavoidable Imbalance / Limitations to Note**:
  - **Single-class subjects**: 13 of the 29 subjects (`101–104, 106–107, 301–307`) have **Correct recordings only** (`0` Incorrect), and `105` has only `2` Incorrect vs `48` Correct. Almost all `Incorrect` recordings (`338` of `340` excluding `202`) come from the `2xx` cohort (`201, 203–207, 209–217`).
  - **Missing gestures in some `2xx` subjects**: `203` has only Gestures `2, 3`; `205` has only `0, 1`; `207` has `0, 1, 3`; `210` has `1, 2, 3`.
  - **Documentation discrepancy**: `docs/dataset_description.md` lists `1,201` raw / `1,199` usable records, whereas the actual dataset in `SkeletonData` has `1,231` raw / `1,229` usable (`1,228` without `202`).

## 3. Decision Required Before Stage 3
Per Stage 2 rules, Subject `202` has **not** been excluded silently. Please confirm whether to:
1. **Exclude Subject `202`** (1 single usable recording, missing Gestures `0–2`, `0` Correct recordings) to satisfy the **20/9 (29-subject)** requirement, **or**
2. **Retain all 30 subjects** and modify the split size (e.g., 21/9 or 20/10).
