"""Choix du seuil sur des jeux de VALIDATION (graines 555 à 557), jamais sur le jeu de test."""
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from app.core.config import ROOT
from app.ml import anomaly

sys.path.insert(0, str(ROOT / "data"))
from generate_logs import build  # noqa: E402


def validation_set(seed: int) -> pd.DataFrame:
    frame = pd.DataFrame(build(seed, datetime(2026, 12, 1, tzinfo=timezone.utc), 10, True))
    frame["id"] = np.arange(1, len(frame) + 1)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    return frame


def main() -> None:
    reference = anomaly.load_csv(ROOT / "data" / "reference_normal.csv")
    for quantile in (0.95, 0.97, 0.98, 0.99):
        anomaly.THRESHOLD_QUANTILE = quantile
        detector = anomaly.Detector(reference)
        scores = []
        for seed in (555, 556, 557):
            data = validation_set(seed)
            scores.append(anomaly.evaluate(detector, data, {})["model"])
        tp, fp, fn = (sum(s[k] for s in scores) for k in ("tp", "fp", "fn"))
        precision, recall = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
        f1 = 2 * precision * recall / max(precision + recall, 1e-9)
        print(f"quantile={quantile}  précision={precision:.2f}  rappel={recall:.2f}  F1={f1:.2f}")


if __name__ == "__main__":
    main()
