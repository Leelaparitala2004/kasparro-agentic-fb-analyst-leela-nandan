# src/agents/insight_agent.py
from typing import Dict, List

class InsightAgent:
    def __init__(self, config: Dict):
        self.config = config

    def generate_hypotheses(self, data_summary: Dict, max_hypotheses: int = None) -> List[Dict]:
        """
        Create hypotheses based on available summary fields.
        Each hypothesis contains 'evidence_needed' keys that EvaluatorAgent will check.
        """
        if max_hypotheses is None:
            max_hypotheses = self.config.get("analysis", {}).get("max_hypotheses", 5)

        hyps = []
        # Hypothesis: CTR drop causes ROAS drop
        if "ctr_mean" in data_summary or "ctr_median" in data_summary:
            hyps.append({
                "id": "H_ctr_roas",
                "statement": "ROAS decline is driven by falling CTR (creative underperformance).",
                "evidence_needed": ["ctr_mean", "roas_trend", "top_creatives_ctr", "low_creatives_ctr"],
                "expected_direction": "roas_down_if_ctr_down",
                "confidence": 0.0
            })
        # Hypothesis: Spend reallocation
        if "spend_by_campaign_top" in data_summary:
            hyps.append({
                "id": "H_spend_realloc",
                "statement": "ROAS decline is caused by reallocation of spend to lower-performing campaigns.",
                "evidence_needed": ["spend_by_campaign_top", "roas_trend"],
                "expected_direction": "roas_down_if_spend_to_low_perf",
                "confidence": 0.0
            })
        # Hypothesis: Frequency / audience fatigue (if roas_trend exists)
        if "roas_trend" in data_summary:
            hyps.append({
                "id": "H_audience_fatigue",
                "statement": "Audience fatigue: increased frequency causing lower engagement and lower ROAS.",
                "evidence_needed": ["roas_trend", "ctr_mean"],
                "expected_direction": "roas_down_if_freq_up",
                "confidence": 0.0
            })
        # Trim to requested length
        return hyps[:max_hypotheses]
