"""
Within-2xx Subject-Level Leave-One-Group-Out (LOGO) CV across all 15 2xx subjects (n=613).
Also checks per-subject class distribution inside 2xx and compares RF vs Logistic Regression
on Accuracy, Macro-F1, Incorrect-Recall, and PR-AUC (without modifying any frozen model).
"""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    recall_score,
)
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TRAIN_CSV = Path("data/processed/train_kinematic_v1.csv")
TEST_CSV = Path("data/processed/test_kinematic_v1.csv")
CONFIG_JSON = Path("tuning/selected_model_config.json")
OUT_JSON = Path("diagnostics/within_2xx_logo_cv.json")


def load_2xx(feature_names: list[str]):
    rows = []
    for p in [TRAIN_CSV, TEST_CSV]:
        with p.open("r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["SubjectID"].startswith("2"):
                    rows.append(r)
    X = np.asarray([[float(r[c]) for c in feature_names] for r in rows], dtype=np.float64)
    y = np.asarray([int(r["Label"]) for r in rows], dtype=np.int64)
    g = np.asarray([r["SubjectID"] for r in rows])
    return X, y, g


def main() -> None:
    cfg = json.loads(CONFIG_JSON.read_text(encoding="utf-8"))
    feature_names = json.loads(Path("data/processed/kinematic_v1_metadata.json").read_text(encoding="utf-8"))["feature_names"]
    params = cfg["params"]

    X, y, g = load_2xx(feature_names)
    subjects = sorted(set(g), key=int)

    # Per-subject distribution inside 2xx
    subj_dist = {}
    for s in subjects:
        m = (g == s)
        c1 = int((y[m] == 1).sum())
        c2 = int((y[m] == 2).sum())
        subj_dist[s] = {"correct": c1, "incorrect": c2, "total": c1 + c2, "has_both": (c1 > 0 and c2 > 0)}

    logo = LeaveOneGroupOut()
    rf_probs = np.zeros(len(y), dtype=np.float64)
    lr_probs = np.zeros(len(y), dtype=np.float64)

    for tr_idx, va_idx in logo.split(X, y, g):
        rf = RandomForestClassifier(**params)
        rf.fit(X[tr_idx], y[tr_idx])
        rf_probs[va_idx] = rf.predict_proba(X[va_idx])[:, list(rf.classes_).index(2)]

        lr = Pipeline([
            ("scaler", StandardScaler()),
            ("lr", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)),
        ])
        lr.fit(X[tr_idx], y[tr_idx])
        lr_probs[va_idx] = lr.predict_proba(X[va_idx])[:, list(lr.classes_).index(2)]

    def summarize(probs):
        preds = np.where(probs >= 0.50, 2, 1)
        return {
            "accuracy": round(float(accuracy_score(y, preds)), 4),
            "macro_f1": round(float(f1_score(y, preds, average="macro")), 4),
            "correct_recall": round(float(recall_score(y, preds, pos_label=1)), 4),
            "incorrect_recall": round(float(recall_score(y, preds, pos_label=2)), 4),
            "pr_auc_incorrect": round(float(average_precision_score((y == 2).astype(int), probs)), 4),
            "confusion_matrix": confusion_matrix(y, preds, labels=[1, 2]).tolist(),
        }

    # 15-subject cluster bootstrap 95% CI on within-2xx LOSO CV + RF vs LR difference
    rng = np.random.default_rng(42)
    idx_by_subj = {s: np.where(g == s)[0] for s in subjects}
    b_rf_acc, b_rf_f1, b_rf_irec, b_rf_pr = [], [], [], []
    b_diff_acc, b_diff_f1, b_diff_irec, b_diff_pr = [], [], [], []

    for _ in range(2000):
        sampled = rng.choice(subjects, size=len(subjects), replace=True)
        b_idx = np.concatenate([idx_by_subj[s] for s in sampled])
        yb = y[b_idx]
        if len(set(yb)) < 2:
            continue
        rf_p = rf_probs[b_idx]
        lr_p = lr_probs[b_idx]
        rf_pred = np.where(rf_p >= 0.50, 2, 1)
        lr_pred = np.where(lr_p >= 0.50, 2, 1)

        ra, rf1 = accuracy_score(yb, rf_pred), f1_score(yb, rf_pred, average="macro")
        ri, rpr = recall_score(yb, rf_pred, pos_label=2), average_precision_score((yb == 2).astype(int), rf_p)
        la, lf1 = accuracy_score(yb, lr_pred), f1_score(yb, lr_pred, average="macro")
        li, lpr = recall_score(yb, lr_pred, pos_label=2), average_precision_score((yb == 2).astype(int), lr_p)

        b_rf_acc.append(ra); b_rf_f1.append(rf1); b_rf_irec.append(ri); b_rf_pr.append(rpr)
        b_diff_acc.append(ra - la); b_diff_f1.append(rf1 - lf1); b_diff_irec.append(ri - li); b_diff_pr.append(rpr - lpr)

    def ci95(arr):
        return [round(float(np.percentile(arr, 2.5)), 4), round(float(np.percentile(arr, 97.5)), 4)]

    out = {
        "cohort": "2xx only (all 15 subjects, n=613: 275 Correct, 338 Incorrect)",
        "subjects_with_both_classes": sum(1 for v in subj_dist.values() if v["has_both"]),
        "total_2xx_subjects": len(subjects),
        "per_subject_distribution": subj_dist,
        "logo_cv_random_forest_exp07": summarize(rf_probs),
        "logo_cv_logistic_regression_scaled": summarize(lr_probs),
        "loso_15subj_bootstrap_95ci": {
            "n_resamples": len(b_rf_acc),
            "rf_accuracy_95ci": ci95(b_rf_acc),
            "rf_macro_f1_95ci": ci95(b_rf_f1),
            "rf_incorrect_recall_95ci": ci95(b_rf_irec),
            "rf_pr_auc_95ci": ci95(b_rf_pr),
            "diff_rf_minus_lr_accuracy_95ci": ci95(b_diff_acc),
            "diff_rf_minus_lr_macro_f1_95ci": ci95(b_diff_f1),
            "diff_rf_minus_lr_incorrect_recall_95ci": ci95(b_diff_irec),
            "diff_rf_minus_lr_pr_auc_95ci": ci95(b_diff_pr),
        },
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"2xx subjects with both classes: {out['subjects_with_both_classes']} / {out['total_2xx_subjects']}")
    print("Within-2xx LOGO CV RF :", out["logo_cv_random_forest_exp07"])
    print("Within-2xx LOGO CV LR :", out["logo_cv_logistic_regression_scaled"])
    print("15-Subj Bootstrap 95% CI:", out["loso_15subj_bootstrap_95ci"])


if __name__ == "__main__":
    main()
