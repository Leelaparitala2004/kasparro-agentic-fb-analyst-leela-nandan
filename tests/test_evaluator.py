"""
Evaluator unit test
"""
import unittest
from agents.evaluator import EvaluatorAgent


class TestEvaluator(unittest.TestCase):
def test_confidence_scoring(self):
config = {"analysis": {"confidence_min": 0.6}}
evaluator = EvaluatorAgent(config)


hypotheses = [
{
"id": "H1",
"statement": "ROAS down due to CTR drop",
"evidence_needed": ["ctr_mean", "roas_trend"]
}
]


data_summary = {
"ctr_mean": 0.02,
"roas_trend": {"2025-01-01": 1.8, "2025-01-02": 1.5}
}


validated = evaluator.evaluate(hypotheses, data_summary)
self.assertEqual(validated[0]["status"], "accepted")
self.assertGreaterEqual(validated[0]["confidence"], 0.6)


if __name__ == '__main__':
unittest.main()