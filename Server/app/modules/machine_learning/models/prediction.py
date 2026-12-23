from pydantic import BaseModel


class MLModelInfo(BaseModel):
    """Metadata describing the loaded Random Forest model bundle."""

    loaded: bool
    model_path: str
    exp_id: str
    num_features: int
    feature_names: list[str]
    threshold_p_incorrect: float
    label_mapping: dict[str, str]


class MLPredictionRequest(BaseModel):
    """Input kinematic_v1 feature vector as a name->value dict or ordered list."""

    features: dict[str, float] | list[float]


class MLPredictionResponse(BaseModel):
    """Binary movement quality prediction from the Random Forest classifier."""

    predicted_label: int
    label_name: str
    prob_correct: float
    prob_incorrect: float
    threshold_p_incorrect: float
    exp_id: str
