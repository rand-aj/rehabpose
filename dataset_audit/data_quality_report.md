# IntelliRehabDS Data Quality Report (Stage 1 Audit)

Audit script: [audit_dataset.py](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/audit_dataset.py)  
Machine-readable output: [dataset_inventory.json](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/dataset_inventory.json)

## 1. File Integrity Checks (`Simplified/`)

| Check | Result | Details |
|---|---|---|
| Empty files (0 bytes or 0 frames) | **PASS (0)** | All 2,589 `.txt` files have $\ge 13$ frames. |
| Column count anomalies ($\ne 75$ values/line) | **PASS (0)** | Every frame in every file has exactly 75 values. |
| Non-numeric values | **PASS (0)** | All values parse cleanly as `float`. |
| `NaN` or `Inf` values | **PASS (0)** | No `NaN` or `±Inf` values found across 228,301 frames. |
| Exact duplicate files (SHA-256) | **PASS (0)** | All 2,589 `Simplified` files have unique content hashes. |
| Very short recordings ($< 10$ frames) | **PASS (0)** | Minimum frame count is 13. |

## 2. File Integrity Checks (`RawData/`)

| Check | Result | Details |
|---|---|---|
| Empty files | **PASS (0)** | All 2,589 `.txt` files are non-empty. |
| Duplicate files (SHA-256) | **PASS (0)** | All 2,589 `RawData` files have unique content hashes. |
| Joint ordering consistency | **PASS (with note)** | All data frames across all 2,589 files use the exact same 25-joint ordering (`SpineBase` at index 0 through `ThumbRight` at index 24). |
| Tracking states | **INFO** | `Tracked`: 5,450,804 \| `Inferred`: 256,712 (4.50%) \| `NotTracked`: 9 (0.00016%). |
| Extra `Version0.1` lines | **ANOMALY (24 files)** | 24 `RawData` files contain 1 extra `Version0.1` line (either repeated at line 2 for `204_18_3_*` [7 files] or trailing at EOF for `205_18_1_*` [17 files]), causing `frames_raw = frames_simp + 1`. |

## 3. Metadata & Structural Observations

1. **Non-data files**: `.DS_Store` is present in `SkeletonData/`, `RawData/`, and `Simplified/` and must be ignored by all loaders.
2. **Coordinate sanity**: `Z` ranges from `0.0` to `3.52355`, `Y` from `-1.09364` to `1.53573`, and `Head.Y > SpineBase.Y` on average by `+0.6844` m (minimum `-0.0652` m). Note that `Z = 0.0` occurs in some frames/joints (likely untracked/origin-zeroed joints) and should be checked during feature extraction in Stage 4.
3. **Subject & Posture Skew**:
   - 30 total subjects exist in the full dataset (`101–107`, `201–207`, `209–217`, `301–307`).
   - `Label_2` (Incorrect) is concentrated in `2xx` subjects (525 of 530 total `Label_2` recordings), whereas `1xx` subjects have 6 `Label_2` recordings and `3xx` subjects have only 1 `Label_2` recording.
   - `sit` is exclusive to `306` and `307`; `Stand-frame` is exclusive to `214`.
4. **Session Metadata**: All 2,589 recordings have `SessionID = 18`, so `SessionID` provides no within-dataset session differentiation.
