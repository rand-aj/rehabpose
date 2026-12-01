from dataclasses import dataclass
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.modules.feature_extraction.services.angle_calculator import (
    calculate_angle_3_points,
    calculate_elbow_angle,
    calculate_shoulder_angle,
    calculate_trunk_lean_sideways_deg,
)


@dataclass
class Pt:
    x: float
    y: float


class TestAngleCalculator(unittest.TestCase):
    def test_right_angle(self):
        angle = calculate_angle_3_points(Pt(0.0, 0.0), Pt(0.0, 1.0), Pt(1.0, 1.0))
        self.assertAlmostEqual(angle, 90.0, places=3)

    def test_elbow_angle_straight_and_bent(self):
        straight = calculate_elbow_angle(
            Pt(0.5, 0.2), Pt(0.5, 0.5), Pt(0.5, 0.8)
        )
        self.assertAlmostEqual(straight, 180.0, places=3)

        bent_90 = calculate_elbow_angle(
            Pt(0.5, 0.2), Pt(0.5, 0.5), Pt(0.8, 0.5)
        )
        self.assertAlmostEqual(bent_90, 90.0, places=3)

    def test_shoulder_angle(self):
        at_side = calculate_shoulder_angle(
            Pt(0.5, 0.7), Pt(0.5, 0.3), Pt(0.5, 0.5)
        )
        self.assertAlmostEqual(at_side, 0.0, places=3)

        raised_90 = calculate_shoulder_angle(
            Pt(0.5, 0.7), Pt(0.5, 0.3), Pt(0.8, 0.3)
        )
        self.assertAlmostEqual(raised_90, 90.0, places=3)

    def test_trunk_lean_upright(self):
        lean = calculate_trunk_lean_sideways_deg(
            Pt(0.55, 0.3), Pt(0.45, 0.3), Pt(0.55, 0.7), Pt(0.45, 0.7)
        )
        self.assertAlmostEqual(lean, 0.0, places=3)


if __name__ == "__main__":
    unittest.main()
