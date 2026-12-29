# Kinect v2 25-Joint Mapping Reference (Stage 4)

Verified directly from `RawData/*.txt` across all 2,589 recordings and validated across all 1,228 eligible target recordings (`2,816,450` joint-frames) by [validate_coordinates.py](file:///c:/Users/rand/Desktop/rehabpose/feature_extraction/validate_coordinates.py).

## 1. Exact 25-Joint Ordering (`Simplified/*.txt`)

Each line in `Simplified/*.txt` contains 75 comma-separated floats corresponding to `(X, Y, Z)` for joints `0` through `24` (columns `3*j`, `3*j+1`, `3*j+2`):

| Index | Joint Name | Simplified Columns (`X, Y, Z`) | Anatomical Role in Target Exercises |
|---:|---|---|---|
| 0 | `SpineBase` | `0, 1, 2` | Trunk base / pelvis reference |
| 1 | `SpineMid` | `3, 4, 5` | Mid-torso |
| 2 | `Neck` | `6, 7, 8` | Cervical reference |
| 3 | `Head` | `9, 10, 11` | Head reference (wrist-to-head distance) |
| 4 | `ShoulderLeft` | `12, 13, 14` | Left elbow & shoulder flexion vertex/proximal |
| 5 | `ElbowLeft` | `15, 16, 17` | Left elbow flexion vertex / shoulder distal |
| 6 | `WristLeft` | `18, 19, 20` | Left elbow flexion distal |
| 7 | `HandLeft` | `21, 22, 23` | Left hand (not used for primary angles) |
| 8 | `ShoulderRight` | `24, 25, 26` | Right elbow & shoulder flexion vertex/proximal |
| 9 | `ElbowRight` | `27, 28, 29` | Right elbow flexion vertex / shoulder distal |
| 10 | `WristRight` | `30, 31, 32` | Right elbow flexion distal |
| 11 | `HandRight` | `33, 34, 35` | Right hand (not used for primary angles) |
| 12 | `HipLeft` | `36, 37, 38` | Lower-body reference (affected by chair/wheelchair) |
| 13 | `KneeLeft` | `39, 40, 41` | Lower-body |
| 14 | `AnkleLeft` | `42, 43, 44` | Lower-body |
| 15 | `FootLeft` | `45, 46, 47` | Lower-body |
| 16 | `HipRight` | `48, 49, 50` | Lower-body reference (affected by chair/wheelchair) |
| 17 | `KneeRight` | `51, 52, 53` | Lower-body |
| 18 | `AnkleRight` | `54, 55, 56` | Lower-body |
| 19 | `FootRight` | `57, 58, 59` | Lower-body |
| 20 | `SpineShoulder` | `60, 61, 62` | Upper trunk reference (shoulder-level spine) |
| 21 | `HandTipLeft` | `63, 64, 65` | Left fingertip |
| 22 | `ThumbLeft` | `66, 67, 68` | Left thumb |
| 23 | `HandTipRight` | `69, 70, 71` | Right fingertip |
| 24 | `ThumbRight` | `72, 73, 74` | Right thumb |

## 2. Coordinate Units & Reference Frame

- **Units**: Consistent with Kinect v2 camera-space meters (`X` in `[-1.14, 1.10]`, `Y` in `[-1.09, 1.54]`, `Z` in `[0.00, 3.52]`).
- **Axis Conventions (verified on `train_manifest.csv`)**:
  - `+Y` is upward (`Head.Y - SpineBase.Y` mean = `+0.6859`).
  - `+X` is toward the subject's right (`ShoulderRight.X - ShoulderLeft.X` mean = `+0.3342`).
  - `+Z` is depth away from the Kinect sensor (`Z > 0` for all tracked joints).

## 3. Missing / Unreliable Joint Observations

- Across all 1,228 eligible recordings (`2,816,450` joint-frames):
  - `Tracked`: `2,673,410` (`94.92%`)
  - `Inferred`: `143,031` (`5.08%`)
  - `NotTracked`: `9` (`0.00032%`) — all 9 occur in **frame 42 of `101_18_0_6_1_chair.txt`**.
- **Zero coordinates**: Exactly `9` joint-frames have `(X, Y, Z) == (0.0, 0.0, 0.0)` (and `Z == 0.0`), matching the exact 9 `NotTracked` instances. Thus, `(0.0, 0.0, 0.0)` represents missing/untracked joint data, NOT a valid body position.
- Feature extraction must guard against `(0.0, 0.0, 0.0)` joints and zero-length bone vectors (`||v|| < 1e-6`).
