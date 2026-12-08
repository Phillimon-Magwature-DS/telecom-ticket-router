import json
import unittest
from fastapi.testclient import TestClient
from app import app
from evaluate import evaluate
from router import DATA


class ServiceTests(unittest.TestCase):
    client = TestClient(app)

    def test_serves_known_ticket(self):
        response = self.client.post("/route", json={"text": "My wallet transfer is pending"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["queue"], "mobile_money")

    def test_abstains_without_matching_features(self):
        self.assertEqual(self.client.post("/route", json={"text": "zzzqqq"}).json()["queue"], "review")

    def test_input_validation(self):
        for text in ["   ", "a"*2001]:
            self.assertEqual(self.client.post("/route", json={"text": text}).status_code, 422)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json()["indexed_examples"], 40)

    def test_split_integrity(self):
        examples = [text.strip().casefold() for splits in json.loads(DATA.read_text()).values()
                    for rows in splits.values() for text in rows]
        self.assertEqual(len(set(examples)), len(examples))

    def test_published_report_matches(self):
        self.assertEqual(evaluate(), json.loads(DATA.parents[1].joinpath("evaluation.json").read_text()))
