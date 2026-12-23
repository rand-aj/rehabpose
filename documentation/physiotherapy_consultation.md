# REHABPOSE – Physiotherapy Consultation Brief (Stage 9)

**Prepared for:** Ömer Hoca & Physiotherapy and Rehabilitation Department  
**Project:** REHABPOSE (TÜBİTAK 2209-A)  
**Status:** Technical Draft — All clinical thresholds, target angles, and safety limits are **Pending Physiotherapist Approval**.

---

## 1. Purpose of the Consultation

REHABPOSE consists of two strictly independent pipelines:
1. **Pipeline A (Research / ML Benchmark):** Random Forest trained on **IntelliRehabDS Kinect 3D** skeleton data (`Correct` vs. `Incorrect` only).
2. **Pipeline B (Live Camera System):** Real-time webcam **MediaPipe 2D** rule-based evaluation (`Correct`, `Incorrect`, and `Incomplete` as a rule-based warning state).

Because **performance on live camera MediaPipe 2D is unknown and must not be inferred from these Kinect 3D results**, and because IntelliRehabDS exhibits cohort/class confounding (`338/340` Incorrect records from cohort `2xx`), the **primary realistic within-patient benchmark** is the 15-patient `2xx` Leave-One-Subject-Out (LOSO) CV (`275` Correct vs. `338` Incorrect, nearly balanced): **`77.81%` Accuracy [95% CI: `71.58%–84.58%`], `77.80%` Macro-F1 [95% CI: `70.77%–84.37%`], `72.78%` Incorrect Recall [95% CI: `58.37%–84.16%`, ~60–85%], `0.8632` PR-AUC [95% CI: `0.6938–0.9408`]** (with `15` subjects, percentile bootstrap CIs are a lower bound on uncertainty). The `91.03%` accuracy on the 9-subject frozen test set (`n=379`) is a **secondary figure** inflated by `1xx/3xx` healthy subjects. Furthermore: (a) there is no evaluation on `Incorrect` movements outside `2xx`, (b) the sample size is small (`15` patients in LOSO, `9` in test) with slight hyperparameter-selection optimism, and (c) Stage 6 baseline previously accessed the 9-subject test set. **Technical evaluation on IntelliRehabDS Kinect 3D is complete; this ML work package evaluates technical Correct vs. Incorrect classification on the dataset only.** Therefore, **all live clinical thresholds must be defined and approved by physiotherapy experts rather than inferred from the ML model.**

---

## 2. Target Exercises & Movement Phases

Only two upper-limb exercises (left/right variants) are included:

| Exercise | Variant IDs | Movement Phases |
|---|---|---|
| **1. Elbow Flexion** | Left (`Gesture 0`), Right (`Gesture 1`) | **Start/Rest** (arm extended) → **Concentric Flexion** (forearm raised toward shoulder) → **Peak Hold** → **Eccentric Extension** (controlled return to start). |
| **2. Shoulder Flexion** | Left (`Gesture 2`), Right (`Gesture 3`) | **Start/Rest** (arm alongside trunk) → **Concentric Elevation** (arm raised forward in sagittal plane) → **Peak Hold** → **Eccentric Lowering** (controlled return to trunk). |

---

## 3. Proposed Target Joint Angles & Evidence Sources

*(Do NOT use as clinical limits until approved.)*

| Exercise | Measured Angle | Proposed Target Range | Evidence Source | Approval Status |
|---|---|---|---|---|
| **Elbow Flexion** | `Shoulder – Elbow – Wrist` 3D/2D interior angle | Full extension ~`160°–180°` to peak flexion ~`30°–50°` (ROM ~`110°–145°`) | General goniometric kinematics; **Pending Physiotherapist Approval** for patient-specific targets | **Pending Physiotherapist Approval** |
| **Shoulder Flexion** | `Upper Arm` vs. `Trunk Axis` (`SpineShoulder – SpineBase`) | Rest ~`0°–20°` to peak elevation ~`150°–180°` (or personalized safe target) | General goniometric kinematics; **Pending Physiotherapist Approval** for patient-specific targets | **Pending Physiotherapist Approval** |

---

## 4. Safety Limits & Evidence Sources

- **Maximum Safe ROM / Pain-Free Stop Criterion:** **Pending Physiotherapist Approval** (must never force a patient beyond their pain-free range).
- **Speed / Sudden Jerky Movement Warning:** **Pending Physiotherapist Approval** (live system operates at webcam frame rate; safe angular speed limits require clinical guidance).
- **Personalized Calibration:** Baseline ROM captured before exercise start; target percentages (e.g., `%` of calibrated ROM) are **Pending Physiotherapist Approval**.

---

## 5. ROM Approval & Calibration Process

1. **Pre-Session Clinical Screening:** Physiotherapist assesses safe participation and approves per-patient target ROM.
2. **Baseline Calibration in Live System:** Patient performs a guided, pain-free reference repetition (or physiotherapist sets target angle manually).
3. **Rule-Based Threshold Binding:** Approved target angle, tolerance band, and minimum completion threshold are locked per patient before live feedback begins.

---

## 6. Correct / Incorrect / Incomplete Evaluation Criteria

| State | System Role | Proposed Definition | Approval Status |
|---|---|---|---|
| **Correct** | Learned (RF) & Rule-Based (Live) | Target ROM achieved within approved tolerance without excessive compensation. | **Pending Physiotherapist Approval** |
| **Incorrect** | Learned (RF) & Rule-Based (Live) | Movement performed with biomechanical error (e.g., compensatory trunk lean, shoulder hiking, wrong plane). | **Pending Physiotherapist Approval** |
| **Incomplete** | **Live Rule-Based Warning ONLY** (NOT an RF class) | Patient starts repetition but fails to reach minimum target ROM (e.g., `< X%` of target ROM) before returning. | **Pending Physiotherapist Approval** |

---

## 7. Compensatory Movements to Monitor

Based on our kinematic feature analysis (and requiring clinical prioritization):
1. **Trunk Lateral Lean** (leaning sideways away from the active arm).
2. **Trunk Anteroposterior (Forward/Backward) Lean** (leaning back to assist shoulder flexion).
3. **Shoulder Elevation / Asymmetry** (hiking the ipsilateral shoulder during elevation).
4. **Elbow Flexion Substitution** (bending the elbow excessively during Shoulder Flexion) — **Pending Physiotherapist Approval**.

---

## 8. Questions Requiring Physiotherapist Approval (Meeting Agenda)

1. What are the **minimum acceptable ROM** and **target peak angles** for healthy vs. limited-mobility patients in **Elbow Flexion** and **Shoulder Flexion**?
2. What exact **minimum completion threshold** should trigger the **`Incomplete`** warning in the live camera system?
3. How many degrees of **trunk lean** or **shoulder elevation** should be flagged as **`Incorrect` (compensatory)**?
4. What **hard safety limits** (pain, fatigue, excessive speed, or asymmetric posture) should immediately pause or warn during a live session?
5. Should target thresholds be **fixed clinical ranges** or **percentage-based on each patient's calibrated baseline ROM**?
6. For the upcoming **20-participant live camera study** (10 healthy, 10 with movement limitations), what annotation protocol will be used to label `Correct`, `Incorrect`, and `Incomplete`?
