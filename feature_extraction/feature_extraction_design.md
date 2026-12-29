# Feature Extraction Design (Stage 4)

## 1. Two Candidate Representations

To evaluate feature engineering scientifically without premature assumptions, we define two deterministic representations:

| Representation | Input Dimensions | Description | Advantages | Limitations |
|---|---:|---|---|---|
| **1. Raw-Coordinate Baseline** (`raw_coord_baseline`) | `300` (or `304` with `GestureID` one-hot) | `mean, std, min, max` of all 25 joints × 3 `(X, Y, Z)` coordinates across valid frames of each recording. | Zero anatomical assumptions; captures full-body raw pose distribution. | Sensitive to camera distance (`Z`), subject height, and posture (`stand` vs `chair`/`wheelchair`); high dimensionality (`300`) vs `849` train samples. |
| **2. Kinematic Representation** (`kinematic_v1`) | `76` (or `80` with `GestureID` one-hot) | 3D joint angles, ROM, trunk-normalized distances, per-frame angular changes/smoothness, and trunk/shoulder compensation indicators. | Translation- and scale-invariant; directly models target joints and bilateral/trunk compensations. | Relies on 3D vector definitions; cannot measure degrees/second without frame rate; does not imply clinical correctness without physiotherapist validation. |

## 2. Exercise-Specific Relevance

- **Gesture 0 (Elbow Flexion Left)** & **Gesture 1 (Elbow Flexion Right)**: Primarily characterized by $\theta_{\text{elbow},L/R}$, $d_{\text{WS},L/R}$, $d_{\text{WH},L/R}$, and ipsilateral shoulder/trunk compensation.
- **Gesture 2 (Shoulder Flexion Left)** & **Gesture 3 (Shoulder Flexion Right)**: Primarily characterized by $\theta_{\text{shoulder},L/R}$, trunk inclination/lean ($\theta_{\text{trunk}}$, $\Delta X_{\text{trunk}}, \Delta Z_{\text{trunk}}$), and bilateral shoulder asymmetry ($\Delta Y_{\text{sh}}$).
- All 4 exercises share the same unified `80`-feature vector so one multi-exercise Random Forest model can be trained, with `GestureID` one-hot encoding evaluated both included and excluded in training-side validation.

## 3. Strict Methodological Rules
1. **1 recording = 1 sample**; original frame order preserved; no resampling, padding, or truncation.
2. **Pipeline isolation**: Only IntelliRehabDS Kinect 3D data is used; MediaPipe 2D features are never mixed.
3. **Zero leakage**: No test data or test labels were used to design, select, or tune features.
4. **No clinical claims**: Kinematic features are mathematical descriptors; clinical thresholds remain **Pending Physiotherapist Approval**.
