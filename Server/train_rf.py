"""Leakage-free 3D Random Forest training & evaluation pipeline on IntelliRehabDS."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.model_selection import GroupKFold

# Kinect v2 25-joint indices (verified from RawData)
IDX_SPINE_BASE = 0
IDX_SHOULDER_L = 4
IDX_ELBOW_L = 5
IDX_WRIST_L = 6
IDX_SHOULDER_R = 8
IDX_ELBOW_R = 9
IDX_WRIST_R = 10
IDX_HIP_L = 12
IDX_HIP_R = 16
IDX_SPINE_SHOULDER = 20

# Target exercises in IntelliRehabDS (verified from joint ROMs):
# 0: Elbow Flexion Right, 1: Elbow Flexion Left
# 2: Shoulder Flexion Right, 3: Shoulder Flexion Left
TARGET_EXERCISES = {"0", "1", "2", "3"}


def angle_3d(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Compute 3D angle (degrees) at vertex b formed by points a-b-c for each frame."""
    v1 = a - b
    v2 = c - b
    n1 = np.linalg.norm(v1, axis=1)
    n2 = np.linalg.norm(v2, axis=1)
    denom = np.maximum(n1 * n2, 1e-8)
    cos_theta = np.clip(np.sum(v1 * v2, axis=1) / denom, -1.0, 1.0)
    return np.degrees(np.arccos(cos_theta))


def trunk_tilt_3d(spine_base: np.ndarray, spine_shoulder: np.ndarray) -> np.ndarray:
    """Angle (degrees) between torso vector and vertical Y-axis."""
    torso = spine_shoulder - spine_base
    norm = np.maximum(np.linalg.norm(torso, axis=1), 1e-8)
    cos_y = np.clip(torso[:, 1] / norm, -1.0, 1.0)
    return np.degrees(np.arccos(cos_y))


def extract_features_from_file(path: Path) -> tuple[list[float], dict[str, float]]:
    """Load a Simplified skeleton file (N x 75) and extract 3D kinematic features."""
    raw = np.loadtxt(path, delimiter=",", dtype=np.float64)
    if raw.ndim == 1:
        raw = raw.reshape(1, -1)
    frames = raw.reshape(raw.shape[0], 25, 3)

    _, _, ex_id, _, _, _ = path.stem.split("_")
    is_elbow = ex_id in {"0", "1"}
    is_right = ex_id in {"0", "2"}

    s_idx = IDX_SHOULDER_R if is_right else IDX_SHOULDER_L
    e_idx = IDX_ELBOW_R if is_right else IDX_ELBOW_L
    w_idx = IDX_WRIST_R if is_right else IDX_WRIST_L
    h_idx = IDX_HIP_R if is_right else IDX_HIP_L

    shoulder = frames[:, s_idx, :]
    elbow = frames[:, e_idx, :]
    wrist = frames[:, w_idx, :]
    hip = frames[:, h_idx, :]
    spine_base = frames[:, IDX_SPINE_BASE, :]
    spine_shoulder = frames[:, IDX_SPINE_SHOULDER, :]
    sh_l = frames[:, IDX_SHOULDER_L, :]
    sh_r = frames[:, IDX_SHOULDER_R, :]

    elbow_ang = angle_3d(shoulder, elbow, wrist)
    shoulder_ang = angle_3d(hip, shoulder, elbow)

    primary = elbow_ang if is_elbow else shoulder_ang
    secondary = shoulder_ang if is_elbow else elbow_ang

    # Angular velocity (assuming 30 Hz Kinect v2)
    fps = 30.0
    if len(primary) > 1:
        vel = np.diff(primary) * fps
        abs_vel = np.abs(vel)
    else:
        abs_vel = np.array([0.0])

    # Trunk tilt & shoulder elevation asymmetry
    tilt = trunk_tilt_3d(spine_base, spine_shoulder)
    torso_len = np.maximum(np.linalg.norm(spine_shoulder - spine_base, axis=1), 1e-4)
    sh_asym = np.abs(sh_l[:, 1] - sh_r[:, 1]) / torso_len

    rom = float(np.max(primary) - np.min(primary))
    tilt_rom = float(np.max(tilt) - np.min(tilt))

    feats = [
        float(np.min(primary)),
        float(np.max(primary)),
        float(np.mean(primary)),
        float(np.std(primary)),
        rom,
        float(primary[0]),
        float(primary[-1]),
        float(np.percentile(primary, 10)),
        float(np.percentile(primary, 90)),
        float(np.min(secondary)),
        float(np.max(secondary)),
        float(np.mean(secondary)),
        float(np.max(secondary) - np.min(secondary)),
        float(np.max(abs_vel)),
        float(np.mean(abs_vel)),
        float(np.std(abs_vel)),
        float(np.max(tilt)),
        float(np.mean(tilt)),
        tilt_rom,
        float(np.max(sh_asym)),
        float(np.mean(sh_asym)),
        float(len(primary)),
        float(len(primary) / fps),
        1.0 if is_elbow else 0.0,
        1.0 if is_right else 0.0,
    ]
    summary = {
        "rom_deg": rom,
        "tilt_rom_deg": tilt_rom,
        "is_elbow": 1.0 if is_elbow else 0.0,
    }
    return feats, summary


FEATURE_NAMES = [
    "primary_min_deg",
    "primary_max_deg",
    "primary_mean_deg",
    "primary_std_deg",
    "primary_rom_deg",
    "primary_start_deg",
    "primary_end_deg",
    "primary_p10_deg",
    "primary_p90_deg",
    "secondary_min_deg",
    "secondary_max_deg",
    "secondary_mean_deg",
    "secondary_rom_deg",
    "speed_max_deg_s",
    "speed_mean_deg_s",
    "speed_std_deg_s",
    "trunk_tilt_max_deg",
    "trunk_tilt_mean_deg",
    "trunk_tilt_rom_deg",
    "shoulder_asym_max",
    "shoulder_asym_mean",
    "num_frames",
    "duration_s",
    "is_elbow_flexion",
    "is_right_side",
]


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    acc = float(accuracy_score(y_true, y_pred))
    macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
    prec, rec, f1, sup = precision_recall_fscore_support(
        y_true, y_pred, labels=[1, 0], average=None, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=[1, 0]).tolist()
    return {
        "accuracy": round(acc, 4),
        "macro_f1": round(macro_f1, 4),
        "per_class": {
            "Correct": {
                "precision": round(float(prec[0]), 4),
                "recall": round(float(rec[0]), 4),
                "f1": round(float(f1[0]), 4),
                "support": int(sup[0]),
            },
            "Incorrect": {
                "precision": round(float(prec[1]), 4),
                "recall": round(float(rec[1]), 4),
                "f1": round(float(f1[1]), 4),
                "support": int(sup[1]),
            },
        },
        "confusion_matrix_labels": ["Correct", "Incorrect"],
        "confusion_matrix": cm,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    data_dir = repo_root / "SkeletonData" / "SkeletonData" / "Simplified"
    model_out = repo_root / "models" / "random_forest" / "trained" / "random_forest.joblib"
    meta_out = repo_root / "models" / "random_forest" / "metadata" / "model_metadata.json"

    files = sorted(data_dir.glob("*.txt"))
    X_list, y_list, groups_list, summaries = [], [], [], []
    excluded_exceptional = 0

    for f in files:
        subj, _, ex, _, lbl, _ = f.stem.split("_")
        if ex not in TARGET_EXERCISES:
            continue
        if lbl == "3":
            excluded_exceptional += 1
            continue
        if subj == "202":
            continue
        if lbl not in {"1", "2"}:
            continue
        feats, summ = extract_features_from_file(f)
        X_list.append(feats)
        # 1 = Correct, 0 = Incorrect
        y_list.append(1 if lbl == "1" else 0)
        groups_list.append(subj)
        summaries.append(summ)

    X = np.array(X_list, dtype=np.float64)
    y = np.array(y_list, dtype=np.int64)
    groups = np.array(groups_list)

    unique_subjects = sorted(set(groups))
    # Subject-based split: 20 train subjects / 9 test subjects (zero overlap)
    # Stratified across healthy (1xx, 3xx: 14 subjects -> 10 train, 4 test)
    # and patient (2xx excl. 202: 15 subjects -> 10 train, 5 test) groups.
    healthy = sorted(s for s in unique_subjects if s.startswith(("1", "3")))
    patients = sorted(s for s in unique_subjects if s.startswith("2"))
    patients_sorted = sorted(
        patients,
        key=lambda s: (int(((groups == s) & (y == 0)).sum()), s),
    )
    test_healthy = healthy[2::3]          # 4 healthy subjects
    test_patients = patients_sorted[1::3] # 5 patient subjects
    test_subjects = sorted(test_healthy + test_patients)
    train_subjects = sorted(s for s in unique_subjects if s not in test_subjects)

    assert len(train_subjects) == 20 and len(test_subjects) == 9
    assert set(train_subjects).isdisjoint(set(test_subjects))

    train_mask = np.isin(groups, train_subjects)
    test_mask = np.isin(groups, test_subjects)

    X_train, y_train, g_train = X[train_mask], y[train_mask], groups[train_mask]
    X_test, y_test, g_test = X[test_mask], y[test_mask], groups[test_mask]

    print(f"Total usable records: {len(y)} (excluded exceptional label '3': {excluded_exceptional})")
    print(f"Subjects: {len(unique_subjects)} total -> {len(train_subjects)} train, {len(test_subjects)} test")
    print(f"Train records: {len(y_train)} (Correct={int((y_train==1).sum())}, Incorrect={int((y_train==0).sum())})")
    print(f"Test records : {len(y_test)} (Correct={int((y_test==1).sum())}, Incorrect={int((y_test==0).sum())})")

    # GroupKFold CV on TRAINING SET ONLY
    gkf = GroupKFold(n_splits=5)
    param_grid = [
        {"n_estimators": 200, "max_depth": None, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": None},
        {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 2, "max_features": "sqrt", "class_weight": "balanced"},
        {"n_estimators": 300, "max_depth": 15, "min_samples_leaf": 2, "max_features": "sqrt", "class_weight": "balanced_subsample"},
        {"n_estimators": 400, "max_depth": 20, "min_samples_leaf": 1, "max_features": 0.5, "class_weight": "balanced"},
        {"n_estimators": 300, "max_depth": 12, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced"},
    ]

    best_cv_f1 = -1.0
    best_params = None
    cv_results = []

    for params in param_grid:
        fold_f1s = []
        for tr_idx, va_idx in gkf.split(X_train, y_train, g_train):
            clf = RandomForestClassifier(random_state=42, n_jobs=-1, **params)
            clf.fit(X_train[tr_idx], y_train[tr_idx])
            preds = clf.predict(X_train[va_idx])
            fold_f1s.append(f1_score(y_train[va_idx], preds, average="macro", zero_division=0))
        mean_f1 = float(np.mean(fold_f1s))
        cv_results.append({"params": params, "cv_macro_f1": round(mean_f1, 4)})
        if mean_f1 > best_cv_f1:
            best_cv_f1 = mean_f1
            best_params = params

    print(f"\nBest GroupKFold (5-fold) CV Macro-F1 on Train: {best_cv_f1:.4f} with {best_params}")

    # Train final model on full training set
    final_rf = RandomForestClassifier(random_state=42, n_jobs=-1, **best_params)
    final_rf.fit(X_train, y_train)
    rf_test_preds = final_rf.predict(X_test)
    rf_metrics = evaluate_predictions(y_test, rf_test_preds)

    # Baseline 1: Majority Class (from training set)
    majority_class = int(Counter(y_train.tolist()).most_common(1)[0][0])
    maj_preds = np.full_like(y_test, majority_class)
    maj_metrics = evaluate_predictions(y_test, maj_preds)

    # Baseline 2: Rule-based 3D ROM + Trunk Tilt baseline (thresholds tuned on TRAINING SET ONLY)
    train_summaries = [s for s, m in zip(summaries, train_mask) if m]
    test_summaries = [s for s, m in zip(summaries, test_mask) if m]

    best_rule_f1 = -1.0
    best_rule_cfg = (80.0, 90.0, 15.0)
    for e_rom in (60.0, 75.0, 90.0, 105.0):
        for s_rom in (70.0, 90.0, 110.0, 125.0):
            for t_max in (10.0, 15.0, 20.0, 30.0):
                tr_preds = np.array([
                    1
                    if (s["rom_deg"] >= (e_rom if s["is_elbow"] == 1.0 else s_rom) and s["tilt_rom_deg"] <= t_max)
                    else 0
                    for s in train_summaries
                ])
                f1_val = f1_score(y_train, tr_preds, average="macro", zero_division=0)
                if f1_val > best_rule_f1:
                    best_rule_f1 = f1_val
                    best_rule_cfg = (e_rom, s_rom, t_max)

    e_rom_best, s_rom_best, t_max_best = best_rule_cfg
    print(f"Tuned Rule-Based 3D Baseline on Train: elbow_rom>={e_rom_best}, shoulder_rom>={s_rom_best}, tilt_rom<={t_max_best} (Train Macro-F1={best_rule_f1:.4f})")
    rule_preds = np.array([
        1
        if (s["rom_deg"] >= (e_rom_best if s["is_elbow"] == 1.0 else s_rom_best) and s["tilt_rom_deg"] <= t_max_best)
        else 0
        for s in test_summaries
    ])
    rule_metrics = evaluate_predictions(y_test, rule_preds)

    print("\n=== Independent Test Set Results ===")
    for name, m in [
        ("Random Forest", rf_metrics),
        ("Majority Class Baseline", maj_metrics),
        ("Rule-Based 3D Baseline", rule_metrics),
    ]:
        print(f"\n[{name}] Accuracy={m['accuracy']}, Macro-F1={m['macro_f1']}")
        print(f"  Correct  : P={m['per_class']['Correct']['precision']}, R={m['per_class']['Correct']['recall']}, F1={m['per_class']['Correct']['f1']}")
        print(f"  Incorrect: P={m['per_class']['Incorrect']['precision']}, R={m['per_class']['Incorrect']['recall']}, F1={m['per_class']['Incorrect']['f1']}")
        print(f"  Confusion Matrix (rows=true [Correct, Incorrect], cols=pred): {m['confusion_matrix']}")

    # Save model and metadata
    model_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_rf, model_out)

    importances = {
        name: round(float(imp), 4)
        for name, imp in sorted(
            zip(FEATURE_NAMES, final_rf.feature_importances_),
            key=lambda x: x[1],
            reverse=True,
        )
    }

    metadata = {
        "dataset": "IntelliRehabDS (Simplified 3D Kinect v2)",
        "exercises": ["elbow_flexion (0,1)", "shoulder_flexion (2,3)"],
        "excluded_exceptional_records": excluded_exceptional,
        "excluded_subject_202": "Subject 202 excluded (2 exceptional label=3 records + only 1 remaining record)",
        "split": {
            "train_subjects": train_subjects,
            "test_subjects": test_subjects,
            "train_records": int(len(y_train)),
            "test_records": int(len(y_test)),
            "train_class_counts": {"Correct": int((y_train == 1).sum()), "Incorrect": int((y_train == 0).sum())},
            "test_class_counts": {"Correct": int((y_test == 1).sum()), "Incorrect": int((y_test == 0).sum())},
        },
        "cv": {"method": "GroupKFold(n_splits=5)", "best_macro_f1": round(best_cv_f1, 4), "best_params": best_params, "trials": cv_results},
        "test_evaluation": {
            "random_forest": rf_metrics,
            "majority_class_baseline": maj_metrics,
            "rule_based_3d_baseline": rule_metrics,
        },
        "feature_names": FEATURE_NAMES,
        "feature_importances": importances,
    }
    meta_out.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"\nSaved model to {model_out}")
    print(f"Saved metadata to {meta_out}")


if __name__ == "__main__":
    main()
