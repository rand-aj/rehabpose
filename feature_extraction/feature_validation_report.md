# Feature Validation Report (Stage 4)

Validation script: [validate_coordinates.py](file:///c:/Users/rand/Desktop/rehabpose/feature_extraction/validate_coordinates.py)

## 1. Input Coordinate & Tracking Integrity (1,228 Eligible Recordings)

| Check | Result | Finding |
|---|---|---|
| Total recordings checked | `1,228` | `849` Train + `379` Test (all eligible recordings) |
| Total joint-frames | `2,816,450` | `112,658` frames × `25` joints |
| `RawData` tracking states | Verified | `Tracked`: `2,673,410` \| `Inferred`: `143,031` \| `NotTracked`: `9` |
| Exact `(0.0, 0.0, 0.0)` joints | `9` | All `9` occur in frame `42` of `101_18_0_6_1_chair.txt`, matching the `9` `NotTracked` joints |
| Zero-length bone vectors | `3` events | All `3` (`SpineBase-SpineShoulder`, `ShoulderLeft-HipLeft`, `ShoulderRight-HipRight`) occur in that same single frame (`101_18_0_6_1_chair.txt`, frame `42`) |

## 2. Validation Conclusion & Guardrails

1. **Arm angle vectors are 100% non-zero**: `Shoulder-Elbow` and `Elbow-Wrist` vectors had **0** zero-length events across all 112,658 frames.
2. **Trunk/NotTracked guard required**: Frame `42` of `101_18_0_6_1_chair.txt` has `(0,0,0)` on trunk/shoulder/hip joints. Feature extraction must filter out any frame where an involved joint is `(0,0,0)` or where a vector norm is `< 1e-6`.
3. **Coordinate conventions verified on Train**: `+Y` is upward (`Head.Y - SpineBase.Y` mean `+0.6859`), `+X` is subject-right (`ShoulderRight.X - ShoulderLeft.X` mean `+0.3342`).
4. **Stage 4 Status**: **PASSED** — All mathematical formulas, joint indices, and edge-case guards are verified; no model training or test evaluation was performed.
