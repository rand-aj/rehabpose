"""
Stage 7 Correction: Out-of-Fold (OOF) Threshold Sweep for the Selected Configuration
(exp07_bal_d15_l3) using ONLY the 20 training subjects (n=849) and the exact
same 5-fold StratifiedGroupKFold splits. Never loads or accesses test data.
"""

import csv
import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedGroupKFold

TRAIN_CSV = Path("data/processed/train_kinematic_v1.csv")
META_JSON = Path("data/processed/kinematic_v1_metadata.json")
CONFIG_JSON = Path("tuning/selected_model_config.json")
OUT_CSV = Path("tuning/threshold_sweep_exp07.csv")


def load_train_data(feature_names: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    X_list, y_list, g_list = [], [], []
    with TRAIN_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_list.append([float(row[col]) for col in feature_names])
            y_list.append(int(row["Label"]))
            g_list.append(row["SubjectID"])
    X = np.asarray(X_list, dtype=np.float64)
    y = np.asarray(y_list, dtype=np.int64)
    groups = np.asarray(g_list)
    assert len(set(groups)) == 20
    assert len(y) == 849
    return X, y, groups


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    cm = confusion_matrix(y_true, y_pred, labels=[1, 2])
    rep = classification_report(
        y_true, y_pred, labels=[1, 2], target_names=["Correct", "Incorrect"], output_dict=True, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "correct_precision": float(rep["Correct"]["precision"]),
        "correct_recall": float(rep["Correct"]["recall"]),
        "incorrect_precision": float(rep["Incorrect"]["precision"]),
        "incorrect_recall": float(rep["Incorrect"]["recall"]),
        "confusion_matrix": cm.tolist(),
    }


def main() -> None:
    with META_JSON.open("r", encoding="utf-8") as f:
        feature_names = json.load(f)["feature_names"]
    with CONFIG_JSON.open("r", encoding="utf-8") as f:
        cfg = json.load(f)

    assert cfg["selected_exp_id"] == "exp07_bal_d15_l3"
    params = cfg["params"]

    X, y, groups = load_train_data(feature_names)
    cv = StratifiedGroupKFold(n_splits=5)

    oof_prob_inc = np.zeros(len(y), dtype=np.float64)
    for fold_idx, (tr_idx, va_idx) in enumerate(cv.split(X, y, groups), start=1):
        assert len(set(groups[tr_idx]) & set(groups[va_idx])) == 0, f"Overlap in fold {fold_idx}"
        clf = RandomForestClassifier(**params)
        clf.fit(X[tr_idx], y[tr_idx])
        probs = clf.predict_proba(X[va_idx])
        inc_col = list(clf.classes_).index(2)
        oof_prob_inc[va_idx] = probs[:, inc_col]

    # Verify threshold 0.50 matches recorded exp07_bal_d15_l3 OOF metrics identically
    m50 = compute_metrics(y, np.where(oof_prob_inc >= 0.50, 2, 1))
    assert round(m50["macro_f1"], 4) == 0.8422, f"Mismatch at 0.50: {m50['macro_f1']}"
    assert m50["confusion_matrix"] == [[599, 15], [82, 153]], f"CM mismatch: {m50['confusion_matrix']}"

    rows = []
    for thr in [0.35, 0.40, 0.45, 0.50, 0.55]:
        preds = np.where(oof_prob_inc >= thr, 2, 1)
        m = compute_metrics(y, preds)
        rows.append({
            "threshold_p_incorrect": f"{thr:.2f}",
            "oof_accuracy": round(m["accuracy"], 4),
            "oof_macro_precision": round(m["macro_precision"], 4),
            "oof_macro_recall": round(m["macro_recall"], 4),
            "oof_macro_f1": round(m["macro_f1"], 4),
            "oof_correct_precision": round(m["correct_precision"], 4),
            "oof_correct_recall": round(m["correct_recall"], 4),
            "oof_incorrect_precision": round(m["incorrect_precision"], 4),
            "oof_incorrect_recall": round(m["incorrect_recall"], 4),
            "confusion_matrix": str(m["confusion_matrix"]),
        })

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("exp07_bal_d15_l3 OOF threshold sweep complete (20 train subjects only):")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
