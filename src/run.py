# src/run.py
import sys
from src.utils import load_config
from src.orchestrator import Orchestrator

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/run.py \"Analyze ROAS drop in Feb 2025\"")
        return
    query = sys.argv[1]
    cfg = load_config("config/config.yaml")
    orch = Orchestrator(cfg)
    orch.run(query)

if __name__ == "__main__":
    main()
