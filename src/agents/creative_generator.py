# src/agents/creative_generator.py
from typing import Dict, List

class CreativeGenerator:
    def __init__(self, config: Dict):
        self.config = config
        self.max_recs = self.config.get("creatives", {}).get("max_recommendations", 5)
        self.grounding = self.config.get("creatives", {}).get("grounding_fields", ["headline", "primary_text", "description", "call_to_action"])

    def generate_for_low_ctr(self, data_summary: Dict, low_ctr_list: List[str] = None) -> List[Dict]:
        """
        Generate creative recommendations grounded in dataset language where possible.
        low_ctr_list: list of creative_id strings with low CTR (optional)
        """
        recs = []
        low_list = low_ctr_list or list(data_summary.get("low_creatives_ctr", {}).keys())[:self.max_recs]
        base_phrases = ["Limited time offer", "Best Seller", "New Arrival", "Exclusive Deal"]
        # If dataset provides top creatives, try to ground language (simple heuristic)
        for i, cid in enumerate(low_list[:self.max_recs]):
            rec = {
                "creative_id": str(cid),
                "new_headline": f"{base_phrases[i % len(base_phrases)]} — Try {cid}",
                "new_primary_text": "Shop the best undergarments. Comfort meets style.",
                "new_description": "High-quality fabric, tailored fit.",
                "new_call_to_action": "Shop Now"
            }
            recs.append(rec)
        # Fallback synthetic recommendations if none provided
        if not recs:
            for i in range(self.max_recs):
                recs.append({
                    "creative_id": f"gen_{i+1}",
                    "new_headline": base_phrases[i % len(base_phrases)],
                    "new_primary_text": "Grab the trending undergarments with limited-time discount.",
                    "new_description": "Comfortable, durable & affordable.",
                    "new_call_to_action": "Buy Now"
                })
        return recs
