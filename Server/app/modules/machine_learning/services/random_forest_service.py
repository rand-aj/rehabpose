from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from app.modules.machine_learning.models.prediction import MovementPrediction


class RandomForestService:
    """Loads the trained 3D Random Forest model and serves binary predictions."""

    def __init__(self, model_path: str | Path, metadata_path: str | Path | None = None) -> None:
        self._model_path = Path(model_path)
        self._metadata_path = Path(metadata_path) if metadata_path else None
        self._model: Any = None
        self._metadata: dict[str, Any] | None = None

    def load(self) -> None:
        if not self._model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self._model_path}")
        self._model = joblib.load(self._model_path)
        if self._metadata_path and self._metadata_path.exists():
            self._metadata = json.loads(self._metadata_path.read_text(encoding="utf-8"))

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def metadata(self) -> dict[str, Any] | None:
        return self._metadata

    def predict_features(self, features: list[float]) -> MovementPrediction:
        if self._model is None:
            self.load()
        arr = np.asarray(features, dtype=np.float64).reshape(1, -1)
        probs = self._model.predict_proba(arr)[0]
        # Classes in sklearn RF are sorted: [0 (Incorrect), 1 (Correct)]
        p_incorrect = float(probs[0])
        p_correct = float(probs[1])
        label = "Correct" if p_correct >= p_incorrect else "Incorrect"
        confidence = max(p_correct, p_incorrect)
        return MovementPrediction(
            label=label,
            confidence=round(confidence, 4),
            probabilities={
                "Correct": round(p_correct, 4),
                "Incorrect": round(p_incorrect, 4),
            },
        )
