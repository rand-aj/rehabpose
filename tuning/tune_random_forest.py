"""
Stage 7: Internal Validation and Justified Hyperparameter Tuning.

CRITICAL: Uses ONLY data/processed/train_kinematic_v1.csv (20 subjects, 849 recordings).
Never loads, inspects, or evaluates the frozen test set.
Uses 5-fold StratifiedGroupKFold grouped by SubjectID with fold-integrity checks.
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
OUT_DIR = Path("tuning")

RANDOM_SEED = 42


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
    assert not np.isnan(X).any() and not np.isinf(X).any()
    assert len(set(groups)) == 20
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
        "correct_recall": float(rep["Correct"]["recall"]),
        "incorrect_recall": float(rep["Incorrect"]["recall"]),
        "confusion_matrix": cm.tolist(),
    }


def build_candidate_configs() -> list[tuple[str, dict]]:
    """Controlled, justified set of 18 RF configurations."""
    configs = [
        # Baseline reference
        ("exp01_baseline_unweighted", {"n_estimators": 200, "max_depth": None, "min_samples_split": 2, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": None}),
        # Class weighting effects on baseline
        ("exp02_balanced", {"n_estimators": 200, "max_depth": None, "min_samples_split": 2, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp03_balanced_subsample", {"n_estimators": 200, "max_depth": None, "min_samples_split": 2, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": "balanced_subsample"}),
        # Regularization (max_depth, min_samples_leaf, min_samples_split) with balanced
        ("exp04_bal_d10_l1", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 2, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp05_bal_d10_l3", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp06_bal_d10_l5", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 5, "min_samples_leaf": 5, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp07_bal_d15_l3", {"n_estimators": 200, "max_depth": 15, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp08_bal_d15_l5", {"n_estimators": 200, "max_depth": 15, "min_samples_split": 5, "min_samples_leaf": 5, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp09_bal_d8_l3", {"n_estimators": 200, "max_depth": 8, "min_samples_split": 5, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced"}),
        # balanced_subsample with regularization
        ("exp10_balsub_d10_l3", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced_subsample"}),
        ("exp11_balsub_d10_l5", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 5, "min_samples_leaf": 5, "max_features": "sqrt", "class_weight": "balanced_subsample"}),
        ("exp12_balsub_d15_l3", {"n_estimators": 200, "max_depth": 15, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced_subsample"}),
        # Unweighted with regularization (to isolate regularization vs class_weight)
        ("exp13_unw_d10_l3", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": None}),
        ("exp14_unw_d10_l5", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 5, "min_samples_leaf": 5, "max_features": "sqrt", "class_weight": None}),
        # Higher max_features (0.25 = 20 features per split) & n_estimators=400
        ("exp15_bal_d10_l3_mf25", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": 0.25, "class_weight": "balanced"}),
        ("exp16_bal_d10_l5_mf25", {"n_estimators": 200, "max_depth": 10, "min_samples_split": 5, "min_samples_leaf": 5, "max_features": 0.25, "class_weight": "balanced"}),
        ("exp17_bal_d10_l3_n400", {"n_estimators": 400, "max_depth": 10, "min_samples_split": 2, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced"}),
        ("exp18_bal_d10_l5_n400", {"n_estimators": 400, "max_depth": 10, "min_samples_split": 5, "min_samples_leaf": 5, "max_features": "sqrt", "class_weight": "balanced"}),
    ]
    return configs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with META_JSON.open("r", encoding="utf-8") as f:
        feature_names = json.load(f)["feature_names"]

    X, y, groups = load_train_data(feature_names)
    cv = StratifiedGroupKFold(n_splits=5)
    splits = list(cv.split(X, y, groups))

    # Verify fold integrity once
    for fold_idx, (tr_idx, va_idx) in enumerate(splits, start=1):
        assert len(set(groups[tr_idx]) & set(groups[va_idx])) == 0, f"Overlap in fold {fold_idx}"

    configs = build_candidate_configs()
    all_results = []
    csv_rows = []
    oof_probs_by_exp = {}

    for exp_id, params in configs:
        oof_preds = np.zeros_like(y)
        oof_prob_inc = np.zeros(len(y), dtype=np.float64)
        fold_metrics = []

        for fold_idx, (tr_idx, va_idx) in enumerate(splits, start=1):
            clf = RandomForestClassifier(**params, random_state=RANDOM_SEED, n_jobs=-1)
            clf.fit(X[tr_idx], y[tr_idx])
            preds = clf.predict(X[va_idx])
            probs = clf.predict_proba(X[va_idx])
            inc_col = list(clf.classes_).index(2)

            oof_preds[va_idx] = preds
            oof_prob_inc[va_idx] = probs[:, inc_col]
            fold_metrics.append(compute_metrics(y[va_idx], preds))

        oof_m = compute_metrics(y, oof_preds)
        oof_probs_by_exp[exp_id] = oof_prob_inc

        fold_summary = {
            m: {
                "mean": float(np.mean([fm[m] for fm in fold_metrics])),
                "std": float(np.std([fm[m] for fm in fold_metrics])),
            }
            for m in ["accuracy", "macro_precision", "macro_recall", "macro_f1", "correct_recall", "incorrect_recall"]
        }

        rec = {
            "exp_id": exp_id,
            "params": params,
            "oof_metrics": oof_m,
            "fold_mean_std": fold_summary,
        }
        all_results.append(rec)

        csv_rows.append({
            "exp_id": exp_id,
            "n_estimators": params["n_estimators"],
            "max_depth": str(params["max_depth"]),
            "min_samples_split": params["min_samples_split"],
            "min_samples_leaf": params["min_samples_leaf"],
            "max_features": str(params["max_features"]),
            "class_weight": str(params["class_weight"]),
            "oof_accuracy": round(oof_m["accuracy"], 4),
            "oof_macro_precision": round(oof_m["macro_precision"], 4),
            "oof_macro_recall": round(oof_m["macro_recall"], 4),
            "oof_macro_f1": round(oof_m["macro_f1"], 4),
            "oof_correct_recall": round(oof_m["correct_recall"], 4),
            "oof_incorrect_recall": round(oof_m["incorrect_recall"], 4),
            "fold_macro_f1_mean": round(fold_summary["macro_f1"]["mean"], 4),
            "fold_macro_f1_std": round(fold_summary["macro_f1"]["std"], 4),
            "fold_incorrect_rec_mean": round(fold_summary["incorrect_recall"]["mean"], 4),
            "fold_incorrect_rec_std": round(fold_summary["incorrect_recall"]["std"], 4),
            "oof_cm": str(oof_m["confusion_matrix"]),
        })

    # Write hyperparameter_experiments.csv
    with (OUT_DIR / "hyperparameter_experiments.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    # Sort by fold_macro_f1_mean (and oof_macro_f1) to inspect top candidates
    ranked = sorted(
        all_results,
        key=lambda r: (r["fold_mean_std"]["macro_f1"]["mean"], r["oof_metrics"]["macro_f1"]),
        reverse=True,
    )
    best = ranked[0]

    # Threshold analysis on OOF probabilities of the top candidate (training subjects only)
    best_probs = oof_probs_by_exp[best["exp_id"]]
    thresh_analysis = []
    for thr in [0.35, 0.40, 0.45, 0.50, 0.55]:
        t_preds = np.where(best_probs >= thr, 2, 1)
        tm = compute_metrics(y, t_preds)
        thresh_analysis.append({
            "threshold_p_incorrect": thr,
            "oof_accuracy": round(tm["accuracy"], 4),
            "oof_macro_f1": round(tm["macro_f1"], 4),
            "oof_correct_recall": round(tm["correct_recall"], 4),
            "oof_incorrect_recall": round(tm["incorrect_recall"], 4),
            "confusion_matrix": tm["confusion_matrix"],
        })

    tuning_out = {
        "cv_strategy": "StratifiedGroupKFold(n_splits=5) on 20 training subjects (n=849)",
        "random_seed": RANDOM_SEED,
        "experiments": all_results,
        "top_candidate_by_fold_macro_f1": best["exp_id"],
        "threshold_analysis_on_top_candidate_oof": thresh_analysis,
    }
    with (OUT_DIR / "tuning_results.json").open("w", encoding="utf-8") as f:
        json.dump(tuning_out, f, indent=2)

    # Print ranked summary
    print("=== STAGE 7 INTERNAL CV RANKING (20 TRAIN SUBJECTS ONLY) ===")
    for r in ranked[:8]:
        om = r["oof_metrics"]
        fm = r["fold_mean_std"]
        print(
            f"{r['exp_id']:26s} | OOF Macro-F1={om['macro_f1']:.4f} | Fold F1={fm['macro_f1']['mean']:.4f}±{fm['macro_f1']['std']:.4f} | "
            f"C-Rec={om['correct_recall']:.4f} | I-Rec={om['incorrect_recall']:.4f} | Acc={om['accuracy']:.4f}"
        )
    print("\n--- Threshold Analysis on Top Candidate OOF Probabilities ---")
    for t in thresh_analysis:
        print(t)


if __name__ == "__main__":
    main()
