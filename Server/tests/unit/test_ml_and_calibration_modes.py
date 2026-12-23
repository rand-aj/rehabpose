import json
import unittest
from pathlib import Path

from app.core.dependencies import calibration_service, exercise_service, pose_service
from app.modules.machine_learning.services.random_forest_service import RandomForestService
from app.modules.sessions.models.session import CreateSessionRequest
from app.modules.sessions.services.session_service import SessionService


class TestMLAndCalibrationModes(unittest.TestCase):
    def test_exercises_are_flexion_only(self):
        names = [e.name for e in exercise_service.list_exercises()]
        self.assertEqual(names, ["Dirsek Fleksiyonu", "Omuz Fleksiyonu"])
        for n in names:
            self.assertNotIn("Ekstansiyon", n)

    def test_personalized_requires_physiotherapist_approval(self):
        svc = SessionService(pose_service=pose_service, calibration_service=calibration_service)
        with self.assertRaises(ValueError):
            svc.create_session(
                CreateSessionRequest(
                    exercise_id="elbow_flexion",
                    calibration_mode="personalized",
                    personalized_target_rom_deg=85.0,
                    physiotherapist_approved=False,
                )
            )

        approved = svc.create_session(
            CreateSessionRequest(
                exercise_id="elbow_flexion",
                calibration_mode="personalized",
                personalized_target_rom_deg=85.0,
                physiotherapist_approved=True,
            )
        )
        self.assertEqual(approved.calibration_mode, "personalized")
        self.assertEqual(approved.target_rom_deg, 85.0)
        self.assertTrue(approved.physiotherapist_approved)

    def test_fixed_mode_uses_default_threshold(self):
        svc = SessionService(pose_service=pose_service, calibration_service=calibration_service)
        s = svc.create_session(
            CreateSessionRequest(exercise_id="shoulder_flexion", calibration_mode="fixed")
        )
        self.assertEqual(s.calibration_mode, "fixed")
        self.assertEqual(s.target_rom_deg, 125.0)

    def test_random_forest_service_loads_and_predicts(self):
        repo_root = Path(__file__).resolve().parents[3]
        model_path = repo_root / "models" / "random_forest" / "trained" / "random_forest.joblib"
        meta_path = repo_root / "models" / "random_forest" / "metadata" / "model_metadata.json"
        self.assertTrue(model_path.exists())
        self.assertTrue(meta_path.exists())

        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        svc = RandomForestService(model_path=model_path, metadata_path=meta_path)
        pred = svc.predict_features([0.0] * len(meta["feature_names"]))
        self.assertIn(pred.label, ("Correct", "Incorrect"))
        self.assertGreaterEqual(pred.confidence, 0.0)
        self.assertLessEqual(pred.confidence, 1.0)


if __name__ == "__main__":
    unittest.main()
