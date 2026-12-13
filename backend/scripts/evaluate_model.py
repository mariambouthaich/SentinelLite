"""Évalue le modèle et les règles sur le jeu étiqueté et écrit docs/ml-metrics.json."""
import json

from app.core.config import ROOT
from app.ml import anomaly

# Mêmes seuils que la migration 0002.
CONFIGS = {
    "R1": {"min_failures": 5, "window_minutes": 5},
    "R2": {"min_accounts": 3, "window_minutes": 10},
    "R3": {"min_history": 5},
    "R4": {"start_hour": 7, "end_hour": 20},
    "R5": {"max_events": 30, "window_seconds": 60},
}


def main() -> None:
    data = ROOT / "data"
    detector = anomaly.Detector(anomaly.load_csv(data / "reference_normal.csv"))
    metrics = anomaly.evaluate(detector, anomaly.load_csv(data / "eval_logs_labeled.csv"), CONFIGS)
    text = json.dumps(metrics, indent=2, ensure_ascii=False)
    (ROOT / "docs" / "ml-metrics.json").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
