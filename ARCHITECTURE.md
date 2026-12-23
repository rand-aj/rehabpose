# RehabPose Architecture

## Overview

RehabPose follows a modular, domain-driven structure split between a Next.js frontend (`Frontend/`) and a Python backend (`Server/`).

> **Scope Separation:** The 3D Random Forest model (`models/random_forest/` and `Server/train_rf.py`) trained on Kinect v2 data (IntelliRehabDS) is developed and evaluated independently from the live 2D MediaPipe rule-based prototype.

## Frontend Modules (`Frontend/src/modules/`)

1. `exercise_selection` — Browse and select rehabilitation exercises (`Dirsek Fleksiyonu`, `Omuz Fleksiyonu`).
2. `exercise_instructions` — Pre-camera exercise instructions, posture, and camera placement guide.
3. `camera` — Camera quality validation panel and types.
4. `calibration` — Calibration module scaffold (baseline calibration is integrated into `exercise_session`).
5. `exercise_session` — Real-time MediaPipe pose estimation, fixed/personalized calibration mode selection (with physiotherapist approval check), joint angle display, repetition counter, FPS/latency monitoring, and movement feedback.
6. `results` — Post-session summary (`/results`), repetition breakdown, and low-visibility rejection rate.

## Backend Modules (`Server/app/modules/`)

1. `camera` — Incoming frame handling.
2. `pose_estimation` — MediaPipe landmark validation and extraction.
3. `camera_quality_validation` — 5-criteria camera quality validation (distance, angle, lighting, partial occlusion, landmark visibility).
4. `feature_extraction` — Joint angle calculation, movement features, compensatory detection, and 5-state repetition counter.
5. `calibration` — Personalized baseline posture calibration logic.
6. `fixed_thresholds` — Reference threshold configurations.
7. `exercises` — Exercise definitions and metadata (`elbow_flexion`, `shoulder_flexion`).
8. `rule_based_evaluation` — Rule engine for Fixed vs. Personalized ROM evaluation.
9. `machine_learning` — Random Forest inference service (`RandomForestService`).
10. `sessions` — Active ephemeral in-memory session state management.
11. `results` — Session result aggregation and low-visibility rejection rate computation.
12. `evaluation_metrics` — Classification metrics, MAE, and latency/FPS computation.
