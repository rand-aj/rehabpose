# Target Dataset Inventory (Stage 2)

Source dataset: `models/random_forest/SkeletonData/SkeletonData/Simplified/`  
Filter script: [stage2_filter_audit.py](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/stage2_filter_audit.py)  
Retained manifest: [filtered_dataset_manifest.csv](file:///c:/Users/rand/Desktop/rehabpose/data/filtered_dataset_manifest.csv)  
Exclusions log: [filtering_exclusions.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/filtering_exclusions.csv)

## 1. Filtering Summary

| Stage | Recordings | Subjects | Notes |
|---|---:|---:|---|
| Original IntelliRehabDS (`Simplified/`) | 2,589 | 30 | Gestures `0–8`, Labels `1–3` |
| Excluded: Non-target gestures (`4–8`) | -1,358 | — | `4`: 277, `5`: 257, `6`: 260, `7`: 274, `8`: 290 |
| Target gestures (`0–3`) before label filter | 1,231 | 30 | — |
| Excluded: Non-target label (`Label=3` Exceptional) | -2 | — | `202_18_2_1_3_stand.txt`, `202_18_3_2_3_stand.txt` |
| **Retained Target Dataset (`Gestures 0–3`, `Labels 1–2`)** | **1,229** | **30** | **888 Correct (72.25%), 341 Incorrect (27.75%)** |

*(Note: `Incomplete` is NOT a learned class in IntelliRehabDS; it is handled as a live Rule-Based system warning.)*

## 2. Target Gesture × Label Distribution

| GestureID | Exercise | Correct (`1`) | Incorrect (`2`) | Total | Incorrect % |
|---|---|---:|---:|---:|---:|
| `0` | Elbow Flexion Left | 213 | 45 | 258 | 17.44% |
| `1` | Elbow Flexion Right | 234 | 45 | 279 | 16.13% |
| `2` | Shoulder Flexion Left | 229 | 146 | 375 | 38.93% |
| `3` | Shoulder Flexion Right | 212 | 105 | 317 | 33.12% |
| **Total** | **All Target Exercises** | **888** | **341** | **1,229** | **27.75%** |

## 3. Posture × Label Distribution (Target Dataset)

| Posture | Correct (`1`) | Incorrect (`2`) | Total |
|---|---:|---:|---:|
| `stand` | 407 | 104 | 511 |
| `chair` | 305 | 111 | 416 |
| `wheelchair` | 107 | 123 | 230 |
| `sit` | 48 | 0 | 48 |
| `Stand-frame` | 21 | 3 | 24 |
| **Total** | **888** | **341** | **1,229** |

## 4. Subject-Level Class Representation

- **Both Correct & Incorrect (`16` subjects)**: `105, 201, 203, 204, 205, 206, 207, 209, 210, 211, 212, 213, 214, 215, 216, 217`
- **Correct Only (`13` subjects)**: `101, 102, 103, 104, 106, 107, 301, 302, 303, 304, 305, 306, 307`
- **Incorrect Only (`1` subject)**: `202` (only 1 usable recording in target gestures: `GestureID=3`, `Label=2`)

Detailed tables:
- [target_subject_class_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/target_subject_class_distribution.csv)
- [target_gesture_class_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/target_gesture_class_distribution.csv)
- [target_subject_gesture_label_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/target_subject_gesture_label_distribution.csv)
- [target_dataset_inventory.json](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/target_dataset_inventory.json)
