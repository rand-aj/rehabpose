import csv
from pathlib import Path
import sys
import unittest

from fastapi import HTTPException

SERVER_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = SERVER_DIR.parent
sys.path.insert(0, str(SERVER_DIR))

from app.api.api_router import get_ml_model_info, predict_ml_movement
from app.modules.machine_learning.models.prediction import MLPredictionRequest
from app.modules.machine_learning.services.random_forest_service import (
    RandomForestService,
)

MODEL_PATH = REPO_ROOT / "evaluation" / "final_model.joblib"
TEST_CSV = REPO_ROOT / "data" / "processed" / "test_kinematic_v1.csv"


class TestRandomForestService(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.service = RandomForestService(model_path=MODEL_PATH)
        with TEST_CSV.open(encoding="utf-8", newline="") as handle:
            cls.test_rows = list(csv.DictReader(handle))

    def test_get_model_info_returns_stage8_bundle(self) -> None:
        info = self.service.get_model_info()
        self.assertTrue(info.loaded)
        self.assertEqual(info.exp_id, "exp07_bal_d15_l3")
        self.assertEqual(info.num_features, 80)
        self.assertEqual(len(info.feature_names), 80)
        self.assertEqual(info.threshold_p_incorrect, 0.5)
        self.assertEqual(info.label_mapping, {"1": "Correct", "2": "Incorrect"})

    def test_predict_dict_and_list_match_on_real_samples(self) -> None:
        info = self.service.get_model_info()
        for row in self.test_rows[:5]:
            feat_dict = {name: float(row[name]) for name in info.feature_names}
            feat_list = [feat_dict[name] for name in info.feature_names]

            res_dict = self.service.predict(feat_dict)
            res_list = self.service.predict(feat_list)

            self.assertEqual(res_dict.predicted_label, res_list.predicted_label)
            self.assertEqual(res_dict.label_name, res_list.label_name)
            self.assertEqual(res_dict.prob_correct, res_list.prob_correct)
            self.assertEqual(res_dict.prob_incorrect, res_list.prob_incorrect)
            self.assertIn(res_dict.predicted_label, (1, 2))
            self.assertIn(res_dict.label_name, ("Correct", "Incorrect"))
            self.assertAlmostEqual(
                res_dict.prob_correct + res_dict.prob_incorrect, 1.0, places=3
            )

    def test_invalid_inputs_raise_value_error(self) -> None:
        info = self.service.get_model_info()
        sample_row = self.test_rows[0]
        feat_dict = {name: float(sample_row[name]) for name in info.feature_names}
        feat_list = [feat_dict[name] for name in info.feature_names]

        with self.assertRaises(ValueError):
            self.service.predict(feat_list[:-1])

        missing_dict = dict(feat_dict)
        missing_dict.pop(info.feature_names[0])
        with self.assertRaises(ValueError):
            self.service.predict(missing_dict)

        nan_list = list(feat_list)
        nan_list[0] = float("nan")
        with self.assertRaises(ValueError):
            self.service.predict(nan_list)

    def test_router_ml_endpoints(self) -> None:
        info = get_ml_model_info()
        self.assertEqual(info.exp_id, "exp07_bal_d15_l3")
        self.assertEqual(info.num_features, 80)

        sample_row = self.test_rows[0]
        feat_dict = {name: float(sample_row[name]) for name in info.feature_names}
        prediction = predict_ml_movement(MLPredictionRequest(features=feat_dict))
        self.assertEqual(prediction.exp_id, "exp07_bal_d15_l3")
        self.assertIn(prediction.predicted_label, (1, 2))

        with self.assertRaises(HTTPException) as ctx:
            predict_ml_movement(MLPredictionRequest(features=[0.0, 1.0]))
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
