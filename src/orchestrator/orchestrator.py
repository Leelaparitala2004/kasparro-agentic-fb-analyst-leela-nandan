# src/orchestrator.py
import os
from pathlib import Path
from src.utils import load_config, save_json, read_env_or_config_data_path
from src.agents.planner import PlannerAgent
from src.agents.data_agent import DataAgent
from src.agents.insight_agent import InsightAgent
from src.agents.evaluator import EvaluatorAgent
from src.agents.creative_generator import CreativeGenerator

class Orchestrator:
    def __init__(self, config: dict):
        self.config = config
        self.planner = PlannerAgent(config)
        self.data_agent = DataAgent(config)
        self.insight_agent = InsightAgent(config)
        self.evaluator = EvaluatorAgent(config)
        self.creative_gen = CreativeGenerator(config)

    def run(self, query: str):
        print("[orch] Starting run for query:", query)
        plan = self.planner.plan(query, {})
        # choose dataset path
        if self.config.get("data", {}).get("use_sample_data", True):
            data_path = self.config.get("data", {}).get("sample_data_path")
        else:
            data_path = read_env_or_config_data_path(self.config)
        print(f"[orch] Loading data from: {data_path}")
        summarise_rows = self.config.get("data", {}).get("summarize_rows", None)
        # Load DataFrame
        df = self.data_agent.load(data_path, nrows=summarise_rows)
        summary = self.data_agent.summarize(df)
        print("[orch] Data summary keys:", list(summary.keys())[:10])
        # Hypotheses
        max_h = plan.get("max_hypotheses", self.config.get("analysis", {}).get("max_hypotheses", 5))
        hyps = self.insight_agent.generate_hypotheses(summary, max_hypotheses=max_h)
        validated = self.evaluator.evaluate(hyps, summary)
        # Save insights
        insights_path = self.config.get("outputs", {}).get("insights", "reports/insights.json")
        save_json(insights_path, validated)
        # Creatives
        low_ctr_list = list(summary.get("low_creatives_ctr", {}).keys())[:self.config.get("creatives", {}).get("max_recommendations", 5)]
        creative_recs = self.creative_gen.generate_for_low_ctr(summary, low_ctr_list=low_ctr_list)
        creatives_path = self.config.get("outputs", {}).get("creatives", "reports/creatives.json")
        save_json(creatives_path, creative_recs)
        # Report
        report_path = self.config.get("outputs", {}).get("report", "reports/report.md")
        Path(report_path).parent.mkdir(parents=True, exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(f"# FB Ads Report\n\nQuery: {query}\n\n## Validated Insights\n")
            for v in validated:
                f.write(f"### {v['id']}: {v['statement']}\n")
                f.write(f"- status: {v['status']} (confidence: {v['confidence']})\n")
                f.write(f"- evidence: {v['evidence']}\n\n")
            f.write("## Creative Suggestions\n")
            for c in creative_recs:
                f.write(f"- {c['creative_id']} — {c['new_headline']} ({c['new_call_to_action']})\n")
        print("[orch] Run complete. Outputs saved to:", insights_path, creatives_path, report_path)
