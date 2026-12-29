import math
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from app.core.config import BASE_DIR
from app.modules.machine_learning.models.prediction import (
    MLModelInfo,
    MLPredictionResponse,
)

_REQUIRED_BUNDLE_KEYS = ("model", "feature_names", "threshold_p_incorrect")


class RandomForestService:
    """Lazy-loading inference service for the Stage 8 Random Forest bundle."""

    def __init__(self, model_path: str | Path) -> None:
        raw_path = Path(model_path)
        self._model_path: Path = (
            raw_path if raw_path.is_absolute() else (BASE_DIR / raw_path).resolve()
        )
        self._bundle: dict[str, Any] | None = None

    def _ensure_loaded(self) -> dict[str, Any]:
        if self._bundle is not None:
            return self._bundle

        if not self._model_path.exists():
            raise FileNotFoundError(
                f"Random Forest model file not found: {self._model_path}"
            )

        bundle = joblib.load(self._model_path)
        if not isinstance(bundle, dict) or any(
            key not in bundle for key in _REQUIRED_BUNDLE_KEYS
        ):
            raise ValueError(
                "Loaded model artifact must be a dict containing "
                f"{', '.join(_REQUIRED_BUNDLE_KEYS)}"
            )

        self._bundle = bundle
        return self._bundle

    def get_model_info(self) -> MLModelInfo:
        bundle = self._ensure_loaded()
        feature_names = list(bundle["feature_names"])
        raw_mapping = bundle.get("label_mapping") or {1: "Correct", 2: "Incorrect"}
        label_mapping = {str(k): str(v) for k, v in raw_mapping.items()}

        return MLModelInfo(
            loaded=True,
            model_path=str(self._model_path),
            exp_id=str(bundle.get("exp_id", "unknown")),
            num_features=len(feature_names),
            feature_names=feature_names,
            threshold_p_incorrect=float(bundle["threshold_p_incorrect"]),
            label_mapping=label_mapping,
        )

    def predict(
        self, features: dict[str, float] | list[float]
    ) -> MLPredictionResponse:
        bundle = self._ensure_loaded()
        model = bundle["model"]
        feature_names = list(bundle["feature_names"])
        threshold = float(bundle["threshold_p_incorrect"])

        if isinstance(features, dict):
            missing = [name for name in feature_names if name not in features]
            if missing:
                preview = ", ".join(missing[:5])
                suffix = "..." if len(missing) > 5 else ""
                raise ValueError(
                    f"Missing {len(missing)} required feature(s): {preview}{suffix}"
                )
            ordered_values = [features[name] for name in feature_names]
        elif isinstance(features, list):
            if len(features) != len(feature_names):
                raise ValueError(
                    f"Expected {len(feature_names)} features, got {len(features)}"
                )
            ordered_values = features
        else:
            raise ValueError("features must be a dict or a list of floats")

        numeric_values: list[float] = []
        for idx, value in enumerate(ordered_values):
            try:
                num = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Feature '{feature_names[idx]}' must be numeric"
                ) from exc
            if not math.isfinite(num):
                raise ValueError(
                    f"Feature '{feature_names[idx]}' must be finite (got {value})"
                )
            numeric_values.append(num)

        X = np.array([numeric_values], dtype=np.float64)
        probabilities = model.predict_proba(X)[0]
        classes = [int(c) for c in model.classes_]
        if 1 not in classes or 2 not in classes:
            raise ValueError(f"Unexpected model classes: {classes}")

        prob_correct = float(probabilities[classes.index(1)])
        prob_incorrect = float(probabilities[classes.index(2)])
        predicted_label = 2 if prob_incorrect >= threshold else 1
        label_name = "Incorrect" if predicted_label == 2 else "Correct"

        return MLPredictionResponse(
            predicted_label=predicted_label,
            label_name=label_name,
            prob_correct=round(prob_correct, 4),
            prob_incorrect=round(prob_incorrect, 4),
            threshold_p_incorrect=threshold,
            exp_id=str(bundle.get("exp_id", "unknown")),
        )
