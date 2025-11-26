# src/agents/data_agent.py
import pandas as pd
from typing import Dict
from pathlib import Path

class DataAgent:
    def __init__(self, config: Dict):
        self.config = config

    def load(self, path: str, nrows: int = None) -> pd.DataFrame:
        """Load CSV from path (supports Windows style paths)."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found at: {path}")
        if nrows:
            return pd.read_csv(path, nrows=nrows)
        return pd.read_csv(path)

    def summarize(self, df: pd.DataFrame) -> Dict:
        """Return a compact summary (numeric + top creatives) for LLM prompts."""
        summary = {}
        # Normalize column names - lowercase
        df = df.rename(columns={c: c.lower() for c in df.columns})
        # Basic counts
        summary["n_rows"] = int(len(df))
        # Spend, roas, ctr, cpc
        if "spend" in df.columns:
            summary["total_spend"] = float(df["spend"].sum(skipna=True))
        if "roas" in df.columns:
            summary["roas_mean"] = float(df["roas"].mean(skipna=True))
            # recent roas trend (last 14 days if date exists)
            if "date" in df.columns:
                try:
                    df["date"] = pd.to_datetime(df["date"])
                    roas_by_day = df.groupby(df["date"].dt.date)["roas"].mean().sort_index()
                    summary["roas_trend"] = {str(k): float(v) for k, v in roas_by_day.tail(14).items()}
                except Exception:
                    summary["roas_trend"] = {}
        if "ctr" in df.columns:
            summary["ctr_mean"] = float(df["ctr"].mean(skipna=True))
            summary["ctr_median"] = float(df["ctr"].median(skipna=True))
        if "cpc" in df.columns:
            summary["cpc_mean"] = float(df["cpc"].mean(skipna=True))
        # Spend by campaign (top 5)
        if "campaign_name" in df.columns and "spend" in df.columns:
            spend_by_campaign = df.groupby("campaign_name")["spend"].sum().nlargest(5).to_dict()
            summary["spend_by_campaign_top"] = {str(k): float(v) for k, v in spend_by_campaign.items()}
        # Top creatives by CTR
        if "creative_id" in df.columns and "ctr" in df.columns:
            top_creatives = df.groupby("creative_id")["ctr"].mean().nlargest(10).to_dict()
            summary["top_creatives_ctr"] = {str(k): float(v) for k, v in top_creatives.items()}
        # Low CTR creatives (bottom 10)
        if "creative_id" in df.columns and "ctr" in df.columns:
            low_creatives = df.groupby("creative_id")["ctr"].mean().nsmallest(10).to_dict()
            summary["low_creatives_ctr"] = {str(k): float(v) for k, v in low_creatives.items()}
        return summary
