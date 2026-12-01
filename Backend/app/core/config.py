from dataclasses import dataclass, field
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def _parse_cors_origins(raw: str) -> list[str]:
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def _resolve_pose_model_path() -> str:
    env_path = os.getenv("POSE_MODEL_PATH")
    if env_path and Path(env_path).is_file():
        return env_path

    # Check project-level models directory
    project_root = Path(__file__).resolve().parents[3]
    candidate1 = project_root / "models" / "pose_estimation" / "pose_landmarker_lite.task"
    if candidate1.is_file():
        return str(candidate1)

    # Check backend-level models directory
    candidate2 = BASE_DIR / "models" / "pose_estimation" / "pose_landmarker_lite.task"
    if candidate2.is_file():
        return str(candidate2)

    return str(candidate1)


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    app_env: str = os.getenv("APP_ENV", "development")
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    cors_origins: list[str] = field(
        default_factory=lambda: _parse_cors_origins(
            os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
        )
    )
    model_path: str = os.getenv(
        "MODEL_PATH", "../models/random_forest/trained/random_forest.joblib"
    )
    pose_model_path: str = _resolve_pose_model_path()
    min_landmark_visibility: float = float(
        os.getenv("MIN_LANDMARK_VISIBILITY", "0.65")
    )


settings = Settings()
