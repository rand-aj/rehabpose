# Stage 3 Report — Subject-Based 20/9 Train/Test Split

Split manifest: [irds_split.json](file:///c:/Users/rand/Desktop/rehabpose/splits/irds_split.json)  
Validation script: [split_validation.py](file:///c:/Users/rand/Desktop/rehabpose/splits/split_validation.py)  
Train manifest: [train_manifest.csv](file:///c:/Users/rand/Desktop/rehabpose/splits/train_manifest.csv)  
Test manifest: [test_manifest.csv](file:///c:/Users/rand/Desktop/rehabpose/splits/test_manifest.csv)

## 1. Approved Dataset Scope & Exclusion

- **Eligible Subjects**: **29**
- **Eligible Recordings**: **1,228** (`888 Correct`, `340 Incorrect`)
- **Target Gestures**: `0` (Elbow Flexion Left), `1` (Elbow Flexion Right), `2` (Shoulder Flexion Left), `3` (Shoulder Flexion Right)
- **Excluded Subject**: `202` — explicitly approved for exclusion because only 1 usable target recording remains after `Label=3` (Exceptional) filtering, belonging only to Gesture `3` with `0` Correct recordings and `0` recordings in Gestures `0, 1, 2`.

## 2. Selection Method

- **Random Seed**: `42`
- **Stratification**: Cohort-stratified subject-level 20/9 split (`1xx`: 5 train / 2 test; `2xx`: 10 train / 5 test; `3xx`: 5 train / 2 test) selected via [create_split.py](file:///c:/Users/rand/Desktop/rehabpose/splits/create_split.py) to:
  1. Keep zero subject overlap between train and test.
  2. Match the global class ratio (`72.31%` Correct / `27.69%` Incorrect) in both sets.
  3. Ensure all 4 target gestures × 2 classes appear in both sets (`0` missing cells).
  4. Avoid placing all high-Incorrect subjects (`201, 204, 206, 207`) into a single split (`204, 206, 207` in Train; `201, 211, 215, 216` in Test).

## 3. Exact Subject Assignments

- **Training Subjects (20)**: `101, 104, 105, 106, 107, 203, 204, 205, 206, 207, 209, 210, 212, 213, 217, 301, 303, 304, 305, 306`
- **Testing Subjects (9)**: `102, 103, 201, 211, 214, 215, 216, 302, 307`
- **Overlap**: `0` subjects

## 4. Per-Split Class & Gesture Distributions

### Overall Class Distribution
| Split | Subjects | Recordings | Correct (`1`) | Incorrect (`2`) | Incorrect % |
|---|---:|---:|---:|---:|---:|
| **Train** | 20 | 849 (69.14%) | 614 | 235 | 27.68% |
| **Test** | 9 | 379 (30.86%) | 274 | 105 | 27.70% |
| **Total** | **29** | **1,228** | **888** | **340** | **27.69%** |

### Gesture × Class Distribution
| GestureID | Exercise | Train Correct | Train Incorrect | Train Total | Test Correct | Test Incorrect | Test Total |
|---|---|---:|---:|---:|---:|---:|---:|
| `0` | Elbow Flexion Left | 146 | 28 | 174 | 67 | 17 | 84 |
| `1` | Elbow Flexion Right | 161 | 31 | 192 | 73 | 14 | 87 |
| `2` | Shoulder Flexion Left | 164 | 90 | 254 | 65 | 56 | 121 |
| `3` | Shoulder Flexion Right | 143 | 86 | 229 | 69 | 18 | 87 |

## 5. Unavoidable Imbalances & Limitations

1. **Posture `Stand-frame`**: Appears only in Subject `214` (24 recordings, placed in Test).
2. **Posture `chair` Incorrect recordings**: All `111` `chair` Incorrect recordings belong to `204` and `206` (both in Train); Test `chair` recordings (`72`) are all Correct (`102, 103, 302`).
3. **Posture `wheelchair` Incorrect skew**: Test `wheelchair` recordings come from `201` (19 Correct, 73 Incorrect), whereas Train `wheelchair` recordings (`203, 209, 210, 212, 217`) have 88 Correct and 50 Incorrect.
4. **Cohort confounding**: `1xx` and `3xx` subjects are almost exclusively Correct (`105` has 2 Incorrect; all others 0), so Incorrect predictions in both Train and Test come primarily from `2xx` subjects.

## 6. Validation Results

All checks in [split_validation.py](file:///c:/Users/rand/Desktop/rehabpose/splits/split_validation.py) **PASSED**:
- Exactly 20 training subjects and 9 testing subjects.
- Zero subject overlap; Subject `202` excluded.
- All 1,228 eligible recordings assigned exactly once (`849` Train + `379` Test, 0 duplicates, 0 missing).
