import unittest
import json
import hashlib
import os
from pathlib import Path

import pandas as pd

from app import health, metrics, predict, PredictionRequest

class TestModel(unittest.TestCase):

    def test_health(self):
        self.assertEqual(health()["status"], "ok")

    def test_metrics(self):
        result = metrics()

        self.assertEqual(
            result["student_id"],
            "SP23-BAI-001"
        )

        self.assertGreaterEqual(result["accuracy"], 0)
        self.assertLessEqual(result["accuracy"], 1)

        data = pd.read_csv("dataset/train.csv")

        self.assertEqual(
            result["training_rows"],
            len(data)
        )

        digest = hashlib.sha256(
            Path("dataset/train.csv").read_bytes()
        ).hexdigest()

        self.assertEqual(
            result["model_version"],
            digest[:12]
        )

        if os.getenv("GIT_COMMIT"):
            self.assertEqual(
                result["git_sha"],
                os.environ["GIT_COMMIT"]
            )

    def test_prediction(self):
        request = PredictionRequest(records=[{
            "vehicle_density": 1.2,
            "signal_wait": 0.8,
            "weather_risk": 0.4,
            "event_spike": 0.5
        }])

        result = predict(request)

        self.assertEqual(len(result["predictions"]), 1)
        self.assertIn(result["predictions"][0], [0, 1])
        self.assertTrue(
            0 <= result["probabilities"][0] <= 1
        )

if __name__ == "__main__":
    unittest.main()
