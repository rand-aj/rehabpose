"""
Read-only Scientific Diagnostics (Post-Stage 8):
Addresses reviewer concerns without modifying any frozen Stage 3/6/7/8 artifacts:
1. Within-2xx Cohort Evaluation (Crucial confounding test) + Leave-One-Cohort-Out.
2. Subject-Level Cluster Bootstrap 95% CIs (n=2,000 resamples of the 9 test subjects) + PR-AUC.
3. Permutation Importance on 5-fold CV / Test & Logistic Regression comparison on 5-fold CV.
4. Nested StratifiedGroupKFold CV on the 20 training subjects.
"""

import csv
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    recall_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TRAIN_CSV = Path("data/processed/train_kinematic_v1.csv")
TEST_CSV = Path("data/processed/test_kinematic_v1.csv")
CONFIG_JSON = Path("tuning/selected_model_config.json")
MODEL_PATH = Path("evaluation/final_model.joblib")
OUT_DIR = Path("diagnostics")


def load_csv(path: Path, feature_names: list[str]):
    with path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    X = np.asarray([[float(r[c]) for c in feature_names] for r in rows], dtype=np.float64)
    y = np.asarray([int(r["Label"]) for r in rows], dtype=np.int64)
    g = np.asarray([r["SubjectID"] for r in rows])
    return X, y, g


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bundle = joblib.load(MODEL_PATH)
    clf = bundle["model"]
    feature_names = bundle["feature_names"]
    params = json.loads(CONFIG_JSON.read_text(encoding="utf-8"))["params"]

    X_tr, y_tr, g_tr = load_csv(TRAIN_CSV, feature_names)
    X_te, y_te, g_te = load_csv(TEST_CSV, feature_names)

    inc_col = list(clf.classes_).index(2)
    te_probs = clf.predict_proba(X_te)[:, inc_col]
    te_preds = np.where(te_probs >= 0.50, 2, 1)

    # 1. Within-2xx Cohort Evaluation
    m_tr_2xx = np.asarray([s.startswith("2") for s in g_tr])
    m_te_2xx = np.asarray([s.startswith("2") for s in g_te])

    # 1a. Saved final model evaluated ONLY on 2xx test subjects (201, 211, 214, 215, 216)
    saved_on_te_2xx = {
        "n_samples": int(m_te_2xx.sum()),
        "n_correct": int((y_te[m_te_2xx] == 1).sum()),
        "n_incorrect": int((y_te[m_te_2xx] == 2).sum()),
        "accuracy": float(accuracy_score(y_te[m_te_2xx], te_preds[m_te_2xx])),
        "macro_f1": float(f1_score(y_te[m_te_2xx], te_preds[m_te_2xx], average="macro")),
        "correct_recall": float(recall_score(y_te[m_te_2xx], te_preds[m_te_2xx], pos_label=1)),
        "incorrect_recall": float(recall_score(y_te[m_te_2xx], te_preds[m_te_2xx], pos_label=2)),
        "pr_auc_incorrect": float(average_precision_score((y_te[m_te_2xx] == 2).astype(int), te_probs[m_te_2xx])),
    }

    # 1b. Train ONLY on 2xx train subjects (10 subjects) -> Evaluate ONLY on 2xx test subjects (5 subjects)
    clf_2xx = RandomForestClassifier(**params)
    clf_2xx.fit(X_tr[m_tr_2xx], y_tr[m_tr_2xx])
    p_2xx = clf_2xx.predict_proba(X_te[m_te_2xx])[:, list(clf_2xx.classes_).index(2)]
    pred_2xx = np.where(p_2xx >= 0.50, 2, 1)
    within_2xx_only = {
        "train_samples": int(m_tr_2xx.sum()),
        "test_samples": int(m_te_2xx.sum()),
        "accuracy": float(accuracy_score(y_te[m_te_2xx], pred_2xx)),
        "macro_f1": float(f1_score(y_te[m_te_2xx], pred_2xx, average="macro")),
        "correct_recall": float(recall_score(y_te[m_te_2xx], pred_2xx, pos_label=1)),
        "incorrect_recall": float(recall_score(y_te[m_te_2xx], pred_2xx, pos_label=2)),
        "pr_auc_incorrect": float(average_precision_score((y_te[m_te_2xx] == 2).astype(int), p_2xx)),
    }

    # 1c. Leave-One-Cohort-Out: Train on 2xx (all 15 2xx subjects) -> Test on 1xx+3xx (14 subjects, 615 records, 2 Incorrect)
    X_all = np.vstack([X_tr, X_te])
    y_all = np.concatenate([y_tr, y_te])
    g_all = np.concatenate([g_tr, g_te])
    m_all_2xx = np.asarray([s.startswith("2") for s in g_all])
    clf_loco = RandomForestClassifier(**params)
    clf_loco.fit(X_all[m_all_2xx], y_all[m_all_2xx])
    p_13 = clf_loco.predict_proba(X_all[~m_all_2xx])[:, list(clf_loco.classes_).index(2)]
    pred_13 = np.where(p_13 >= 0.50, 2, 1)
    loco_2xx_to_13 = {
        "train_2xx_samples": int(m_all_2xx.sum()),
        "test_1xx_3xx_samples": int((~m_all_2xx).sum()),
        "test_1xx_3xx_correct": int((y_all[~m_all_2xx] == 1).sum()),
        "test_1xx_3xx_incorrect": int((y_all[~m_all_2xx] == 2).sum()),
        "correct_recall_on_1xx_3xx": float(recall_score(y_all[~m_all_2xx], pred_13, pos_label=1)),
        "false_positives_on_1xx_3xx": int(((y_all[~m_all_2xx] == 1) & (pred_13 == 2)).sum()),
        "incorrect_detected_out_of_2": int(((y_all[~m_all_2xx] == 2) & (pred_13 == 2)).sum()),
    }

    # 2. Subject-Level Cluster Bootstrap 95% CI on Frozen Test Set (9 subjects, 2000 resamples)
    rng = np.random.default_rng(42)
    te_subjs = sorted(set(g_te), key=int)
    idx_by_subj = {s: np.where(g_te == s)[0] for s in te_subjs}
    boot_acc, boot_f1, boot_crec, boot_irec, boot_pr = [], [], [], [], []
    for _ in range(2000):
        sampled = rng.choice(te_subjs, size=len(te_subjs), replace=True)
        b_idx = np.concatenate([idx_by_subj[s] for s in sampled])
        yb, pb, prb = y_te[b_idx], te_preds[b_idx], te_probs[b_idx]
        if len(set(yb)) < 2:
            continue
        boot_acc.append(accuracy_score(yb, pb))
        boot_f1.append(f1_score(yb, pb, average="macro"))
        boot_crec.append(recall_score(yb, pb, pos_label=1))
        boot_irec.append(recall_score(yb, pb, pos_label=2))
        boot_pr.append(average_precision_score((yb == 2).astype(int), prb))

    def ci95(arr):
        return [round(float(np.percentile(arr, 2.5)), 4), round(float(np.percentile(arr, 97.5)), 4)]

    bootstrap_ci = {
        "n_resamples": len(boot_acc),
        "pr_auc_incorrect_point": round(float(average_precision_score((y_te == 2).astype(int), te_probs)), 4),
        "accuracy_95ci": ci95(boot_acc),
        "macro_f1_95ci": ci95(boot_f1),
        "correct_recall_95ci": ci95(boot_crec),
        "incorrect_recall_95ci": ci95(boot_irec),
        "pr_auc_incorrect_95ci": ci95(boot_pr),
    }

    # 3. Logistic Regression Comparison + Nested 5x4 CV on 20 Training Subjects
    cv_outer = StratifiedGroupKFold(n_splits=5)
    lr_oof = np.zeros_like(y_tr)
    nested_oof = np.zeros_like(y_tr)
    cand_grid = [
        {"n_estimators": 200, "max_depth": 10, "min_samples_leaf": 3, "class_weight": "balanced"},
        {"n_estimators": 200, "max_depth": 15, "min_samples_leaf": 3, "class_weight": "balanced"},
        {"n_estimators": 200, "max_depth": None, "min_samples_leaf": 1, "class_weight": "balanced"},
    ]

    for tr_idx, va_idx in cv_outer.split(X_tr, y_tr, g_tr):
        # Logistic Regression baseline
        lr = Pipeline([("scaler", StandardScaler()), ("lr", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42))])
        lr.fit(X_tr[tr_idx], y_tr[tr_idx])
        lr_oof[va_idx] = lr.predict(X_tr[va_idx])

        # Inner 4-fold CV for Nested RF
        cv_inner = StratifiedGroupKFold(n_splits=4)
        best_cfg, best_f1 = None, -1.0
        for cfg in cand_grid:
            in_oof = np.zeros(len(tr_idx), dtype=np.int64)
            for itr, iva in cv_inner.split(X_tr[tr_idx], y_tr[tr_idx], g_tr[tr_idx]):
                m = RandomForestClassifier(**cfg, max_features="sqrt", min_samples_split=2, random_state=42, n_jobs=-1)
                m.fit(X_tr[tr_idx][itr], y_tr[tr_idx][itr])
                in_oof[iva] = m.predict(X_tr[tr_idx][iva])
            sc = f1_score(y_tr[tr_idx], in_oof, average="macro")
            if sc > best_f1:
                best_f1 = sc
                best_cfg = cfg
        m_out = RandomForestClassifier(**best_cfg, max_features="sqrt", min_samples_split=2, random_state=42, n_jobs=-1)
        m_out.fit(X_tr[tr_idx], y_tr[tr_idx])
        nested_oof[va_idx] = m_out.predict(X_tr[va_idx])

    lr_vs_nested = {
        "logistic_regression_5fold_oof": {
            "accuracy": round(float(accuracy_score(y_tr, lr_oof)), 4),
            "macro_f1": round(float(f1_score(y_tr, lr_oof, average="macro")), 4),
            "incorrect_recall": round(float(recall_score(y_tr, lr_oof, pos_label=2)), 4),
        },
        "nested_cv_rf_5x4_oof": {
            "accuracy": round(float(accuracy_score(y_tr, nested_oof)), 4),
            "macro_f1": round(float(f1_score(y_tr, nested_oof, average="macro")), 4),
            "incorrect_recall": round(float(recall_score(y_tr, nested_oof, pos_label=2)), 4),
        },
    }

    # 4. Permutation Importance on Frozen Test Set (n_repeats=10, scoring=f1_macro)
    perm = permutation_importance(clf, X_te, y_te, scoring="f1_macro", n_repeats=10, random_state=42, n_jobs=-1)
    top10_perm = sorted(zip(feature_names, perm.importances_mean), key=lambda x: x[1], reverse=True)[:10]

    results = {
        "saved_model_on_2xx_test_only": saved_on_te_2xx,
        "trained_within_2xx_only": within_2xx_only,
        "leave_one_cohort_out_2xx_to_1xx_3xx": loco_2xx_to_13,
        "subject_cluster_bootstrap_95ci": bootstrap_ci,
        "lr_and_nested_cv_on_train": lr_vs_nested,
        "top10_permutation_importance_macro_f1": [[n, round(float(v), 5)] for n, v in top10_perm],
    }
    (OUT_DIR / "scientific_diagnostics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
