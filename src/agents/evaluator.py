# src/agents/evaluator.py
from typing import Dict, List
import time

class EvaluatorAgent:
    def __init__(self, config: Dict):
        self.config = config
        self.min_conf = self.config.get("analysis", {}).get("confidence_min", 0.6)
        self.retries = self.config.get("analysis", {}).get("evaluator_retries", 1)

    def _score_hypothesis(self, hypothesis: Dict, data_summary: Dict) -> (float, Dict):
        """Simple heuristic scoring: count evidence keys found and normalize."""
        evidence = {}
        score = 0.0
        needed = hypothesis.get("evidence_needed", [])
        if not needed:
            return 0.0, evidence
        per_key = 1.0 / len(needed)
        for key in needed:
            if key in data_summary and data_summary.get(key) not in (None, {}, []):
                evidence[key] = data_summary[key]
                score += per_key
        # Clamp score to [0,1]
        score = max(0.0, min(1.0, score))
        return score, evidence

    def evaluate(self, hypotheses: List[Dict], data_summary: Dict) -> List[Dict]:
        validated = []
        attempts = 0
        for h in hypotheses:
            attempts = 0
            while attempts <= self.retries:
                score, evidence = self._score_hypothesis(h, data_summary)
                status = "accepted" if score >= self.min_conf else "rejected"
                validated.append({
                    "id": h.get("id"),
                    "statement": h.get("statement"),
                    "evidence": evidence,
                    "confidence": round(float(score), 2),
                    "status": status
                })
                # If accepted or reached retry limit break
                if status == "accepted" or attempts == self.retries:
                    break
                attempts += 1
                time.sleep(0.1)
        return validated
