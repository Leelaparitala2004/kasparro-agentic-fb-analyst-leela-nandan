"""
Planner Agent
Breaks the user query into a sequence of tasks for downstream agents.
"""

from typing import Dict


class PlannerAgent:
    def __init__(self, config: Dict):
        self.config = config

    def plan(self, query: str, data_summary: Dict) -> Dict:
        """
        Return a structured plan describing tasks for downstream agents.

        Example:
        {
            "query": "...",
            "max_hypotheses": 5,
            "tasks": [
                {"id": "t1", "description": "...", "assigned_agent": "data_agent"},
                ...
            ]
        }
        """
        max_hypotheses = self.config.get("analysis", {}).get("max_hypotheses", 5)

        tasks = [
            {
                "id": "t1",
                "description": "Summarize dataset for ROAS/CTR/CPC trends",
                "assigned_agent": "data_agent"
            },
            {
                "id": "t2",
                "description": f"Generate up to {max_hypotheses} hypotheses explaining ROAS change",
                "assigned_agent": "insight_agent"
            },
            {
                "id": "t3",
                "description": "Validate hypotheses quantitatively",
                "assigned_agent": "evaluator"
            },
            {
                "id": "t4",
                "description": "Generate creative recommendations for low CTR ads",
                "assigned_agent": "creative_generator"
            }
        ]

        return {
            "query": query,
            "max_hypotheses": max_hypotheses,
            "tasks": tasks
        }
