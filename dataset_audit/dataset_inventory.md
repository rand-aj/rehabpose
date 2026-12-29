# IntelliRehabDS Dataset Inventory (Stage 1 Audit)

## 1. Dataset Location and Directory Structure

The original IntelliRehabDS skeleton dataset in this repository is located at:

```text
models/random_forest/SkeletonData/SkeletonData/
├── .DS_Store                    (6,148 bytes, macOS metadata)
├── RawData/                     (2,589 .txt recordings + .DS_Store)
└── Simplified/                  (2,589 .txt recordings + .DS_Store)
```

*(Note: `data/datasets/intellirehabds/` exists as an empty directory; `models/random_forest/SkeletonData/__MACOSX/` contains macOS archive artifacts.)*

## 2. Original Filename Schema

Every recording `.txt` file in both `RawData/` and `Simplified/` follows a 6-part underscore-delimited schema:

`<SubjectID>_<SessionID>_<GestureID>_<RepetitionID>_<Label>_<Posture>.txt`

Example: `101_18_0_1_1_stand.txt`

- **SubjectID**: 3-digit integer identifier (`101`–`107`, `201`–`207`, `209`–`217`, `301`–`307`; note `208` is absent).
- **SessionID**: Observed value is `18` across all 2,589 recordings.
- **GestureID**: Integer `0` through `8` (9 gestures total).
- **RepetitionID**: Integer repetition/sequence index within the subject-gesture-posture series.
- **Label**: Integer `1`, `2`, or `3` (`1` = Correct, `2` = Incorrect, `3` = Exceptional, per project specification).
- **Posture**: Categorical string (`stand`, `chair`, `wheelchair`, `sit`, `Stand-frame`).

`RawData/` and `Simplified/` contain the exact same 2,589 `.txt` filenames (0 files unique to either directory).

## 3. File Formats, Joint Ordering, and Coordinate System

### Observed Facts (Verified Directly from `RawData` and `Simplified`)

1. **`RawData/*.txt`**:
   - Header line: `Version0.1`
   - Frame lines: `<FrameIndex>,<BodyIndex>,<UnknownInteger>,(<JointName>,<TrackingState>,<X>,<Y>,<Z>,<2D_X>,<2D_Y>),...`
   - **Joint count**: 25 joints per frame.
   - **Exact Joint Ordering (0–24)** verified across all 2,589 `RawData` files:
     0. `SpineBase`
     1. `SpineMid`
     2. `Neck`
     3. `Head`
     4. `ShoulderLeft`
     5. `ElbowLeft`
     6. `WristLeft`
     7. `HandLeft`
     8. `ShoulderRight`
     9. `ElbowRight`
     10. `WristRight`
     11. `HandRight`
     12. `HipLeft`
     13. `KneeLeft`
     14. `AnkleLeft`
     15. `FootLeft`
     16. `HipRight`
     17. `KneeRight`
     18. `AnkleRight`
     19. `FootRight`
     20. `SpineShoulder`
     21. `HandTipLeft`
     22. `ThumbLeft`
     23. `HandTipRight`
     24. `ThumbRight`

2. **`Simplified/*.txt`**:
   - No header line.
   - Each line corresponds to one frame and contains **75 comma-separated floating-point values** (`25 joints × 3 coordinates: X, Y, Z`) in the exact joint order above.
   - First-frame comparison across 2,582 files confirms `max(|RawData_XYZ - Simplified_XYZ|) = 0.0`.

3. **Coordinate Ranges & Conventions (Observed in `Simplified`)**:
   - `X`: `[-1.1394, 1.1015]`
   - `Y`: `[-1.0936, 1.5357]` (`Head.Y - SpineBase.Y` mean = `+0.6844`, confirming `+Y` is upward)
   - `Z`: `[0.0000, 3.5236]` (non-negative depth in front of sensor)
   - Values are consistent with Kinect v2 camera space in **meters**.

### Unverified / Not Provided in Raw Files

- **Frame rate / timestamps**: `Simplified/` contains no timestamps or frame rate. `RawData/` contains a third integer column per frame (e.g., `4113, 4145, 4178`), which is not documented with units in the dataset files. Frame rate is therefore NOT inferred.

## 4. Summary Counts (Entire Dataset)

| Metric | Observed Value |
|---|---|
| Total Recordings | 2,589 |
| Total Subjects | 30 (`101–107`, `201–207`, `209–217`, `301–307`) |
| Total Frames (`Simplified`) | 228,301 |
| Joints per Frame | 25 (75 XYZ coordinates) |
| Gesture IDs | 9 (`0` through `8`) |
| Labels | `1`: 2,047 \| `2`: 530 \| `3`: 12 |
| Postures | `stand`: 1,222 \| `chair`: 844 \| `wheelchair`: 361 \| `sit`: 110 \| `Stand-frame`: 52 |
| Session IDs | `18` (all 2,589 recordings) |

## 5. Frame-Count Distribution (`Simplified`)

- **Min**: 13 frames
- **5th percentile**: 34 frames
- **25th percentile**: 50 frames
- **Median**: 64 frames
- **Mean (SD)**: 88.18 (136.00) frames
- **75th percentile**: 89 frames
- **95th percentile**: 200 frames
- **Max**: 4,736 frames

## 6. Distribution Tables

Detailed per-subject, per-gesture, and per-posture breakdowns are saved in:
- [subject_class_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/subject_class_distribution.csv)
- [gesture_class_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/gesture_class_distribution.csv)
- [posture_class_distribution.csv](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/posture_class_distribution.csv)
- [dataset_inventory.json](file:///c:/Users/rand/Desktop/rehabpose/dataset_audit/dataset_inventory.json)

## 7. Observed Facts vs. Assumptions & Unresolved Questions

- **Observed Facts**:
  - The full dataset contains **30 subjects** (not 29 as mentioned in `docs/dataset_description.md`).
  - Subject `208` is missing from the `201–217` sequence.
  - Several subjects (`201`, `202`, `203`, `205`, `207`, `209`, `210`) do not have all 9 gestures (see `NumGestures` in `subject_class_distribution.csv`).
  - Posture `Stand-frame` appears only for subject `214`; `sit` appears only for subjects `306` and `307`.
- **Assumptions / External Context**:
  - Subject ID prefixes `1xx`, `2xx`, `3xx` likely correspond to participant cohorts (e.g., healthy vs. patients), and `Label` 1/2/3 definitions come from the supervisor's specification and Miron et al. (2021).
- **Unresolved Questions for Stage 2**:
  1. Which of the 30 subjects have recordings for the target gestures `0, 1, 2, 3`? (If 1 subject has none, that could explain the 29-subject count in the supervisor's 20/9 split requirement.)
  2. How should `RawData` vs. `Simplified` be handled in feature extraction, given that `Simplified` has 0 frame-level anomalies while `RawData` has 24 files with a duplicate/trailing `Version0.1` line and 9 `NotTracked` joint instances?
