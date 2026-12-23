# Feature Definitions & Mathematical Formulas (Stage 4)

All features are computed per recording (1 recording = 1 sample) using `Simplified/*.txt` in original frame order, without resampling, padding, or truncation. Frames where any required joint for a given feature is `(0, 0, 0)` or where a vector norm is `< 1e-6` are excluded from that feature's per-frame sequence.

## 1. Helper Functions

Given 3D joint positions $\mathbf{p}_a, \mathbf{p}_b, \mathbf{p}_c \in \mathbb{R}^3$:
- **Vector**: $\vec{v}(\mathbf{p}_a, \mathbf{p}_b) = \mathbf{p}_b - \mathbf{p}_a$
- **Euclidean distance**: $d(\mathbf{p}_a, \mathbf{p}_b) = \|\mathbf{p}_b - \mathbf{p}_a\|_2$
- **3D Angle at vertex $\mathbf{p}_b$** (in degrees, $[0^\circ, 180^\circ]$):
$$\theta(\mathbf{p}_a, \mathbf{p}_b, \mathbf{p}_c) = \arccos\left(\operatorname{clip}\left(\frac{(\mathbf{p}_a - \mathbf{p}_b) \cdot (\mathbf{p}_c - \mathbf{p}_b)}{\|\mathbf{p}_a - \mathbf{p}_b\|_2 \, \|\mathbf{p}_c - \mathbf{p}_b\|_2}, -1, 1\right)\right) \cdot \frac{180}{\pi}$$
- **Trunk length**: $L_{\text{trunk}}(t) = \|\mathbf{p}_{\text{SpineShoulder}}(t) - \mathbf{p}_{\text{SpineBase}}(t)\|_2$

## 2. Kinematic Feature Representation (`kinematic_v1` — 80 Features)

### A. Joint Angles & Range of Motion (20 features)
For each frame $t$:
1. **Left Elbow Angle** ($\theta_{\text{elbow},L}$): $\theta(\text{ShoulderLeft}[4], \text{ElbowLeft}[5], \text{WristLeft}[6])$
2. **Right Elbow Angle** ($\theta_{\text{elbow},R}$): $\theta(\text{ShoulderRight}[8], \text{ElbowRight}[9], \text{WristRight}[10])$
3. **Left Shoulder Flexion/Elevation Angle** ($\theta_{\text{shoulder},L}$): angle between upper-arm $\vec{u} = \text{ElbowLeft}[5] - \text{ShoulderLeft}[4]$ and trunk-downward $\vec{v} = \text{SpineBase}[0] - \text{SpineShoulder}[20]$ ($\approx 0^\circ$ arm down, $\approx 90^\circ$ horizontal, $\approx 180^\circ$ overhead).
4. **Right Shoulder Flexion/Elevation Angle** ($\theta_{\text{shoulder},R}$): angle between $\vec{u} = \text{ElbowRight}[9] - \text{ShoulderRight}[8]$ and $\vec{v} = \text{SpineBase}[0] - \text{SpineShoulder}[20]$.

Per-recording aggregations (5 × 4 = 20 features, units: degrees): `min`, `max`, `rom = max - min`, `mean`, `std`.

### B. Trunk-Normalized Relative Distances (20 features)
For each frame $t$ (dimensionless ratio to $L_{\text{trunk}}(t)$):
1. $d_{\text{WS},L}(t) = d(\text{WristLeft}[6], \text{ShoulderLeft}[4]) / L_{\text{trunk}}(t)$
2. $d_{\text{WS},R}(t) = d(\text{WristRight}[10], \text{ShoulderRight}[8]) / L_{\text{trunk}}(t)$
3. $d_{\text{WH},L}(t) = d(\text{WristLeft}[6], \text{Head}[3]) / L_{\text{trunk}}(t)$
4. $d_{\text{WH},R}(t) = d(\text{WristRight}[10], \text{Head}[3]) / L_{\text{trunk}}(t)$

Per-recording aggregations (5 × 4 = 20 features): `min`, `max`, `range = max - min`, `mean`, `std`.

### C. Per-Frame Temporal & Smoothness Features (16 features)
For each angle series $\theta(t)$ with $N$ valid frames ($N \ge 3$):
- **First difference** (degrees/frame): $\Delta \theta(t) = |\theta(t+1) - \theta(t)|$
- **Second difference / smoothness proxy** (degrees/frame²): $\Delta^2 \theta(t) = |\theta(t+2) - 2\theta(t+1) + \theta(t)|$

Per-recording aggregations (4 × 4 = 16 features): `mean_abs_diff`, `max_abs_diff`, `std_abs_diff`, `mean_abs_second_diff`.

### D. Trunk & Shoulder Compensation Features (20 features)
1. **Trunk Inclination Angle** ($\theta_{\text{trunk}}$, degrees): angle between $\text{SpineShoulder}[20] - \text{SpineBase}[0]$ and world vertical $(0, 1, 0)$.
2. **Lateral Trunk Lean** (dimensionless): $(\text{SpineShoulder}.X - \text{SpineBase}.X) / L_{\text{trunk}}(t)$
3. **Anteroposterior Trunk Lean** (dimensionless): $(\text{SpineShoulder}.Z - \text{SpineBase}.Z) / L_{\text{trunk}}(t)$
4. **Shoulder Height Asymmetry** (dimensionless): $(\text{ShoulderLeft}.Y - \text{ShoulderRight}.Y) / L_{\text{trunk}}(t)$

Per-recording aggregations (5 × 4 = 20 features): `min`, `max`, `range = max - min`, `mean`, `std`.

### E. Exercise Identity (4 features)
- One-hot `GestureID`: `gesture_0`, `gesture_1`, `gesture_2`, `gesture_3` (4 binary features).

## 3. Unavailable / Excluded Features
- **Angular velocity (deg/s)** & **Movement duration (s)**: **UNAVAILABLE** (no verified frame rate or timestamps in `Simplified/`).
- **Metadata**: `SubjectID`, `RecordingID`, `Label`, `Posture` are **strictly excluded** from model features.
