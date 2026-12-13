"""Détection d'anomalies (Isolation Forest) sur des agrégats numériques par compte, IP et fenêtre.

Le modèle apprend sur `reference_normal.csv` (activité normale, période distincte) ;
le seuil est fixé sur cette référence, jamais sur les données évaluées.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from app.services import rules_engine

WINDOW = "10min"
FEATURES = ["events", "failures", "user_failures", "ip_failures", "ip_events", "hour"]
# Choisi sur un jeu de validation distinct du jeu de test (scripts/select_threshold.py).
THRESHOLD_QUANTILE = 0.97
PARAMS = {"n_estimators": 200, "max_samples": 256, "random_state": 42}


def build_features(events: pd.DataFrame) -> pd.DataFrame:
    data = events.assign(window=events.timestamp.dt.floor(WINDOW),
                         failure=(events.event_type == "login_failed").astype(int))
    rows = data.groupby(["window", "username", "source_ip"], as_index=False).agg(
        events=("id", "size"), failures=("failure", "sum"), event_ids=("id", list))
    rows["user_failures"] = rows.groupby(["window", "username"])["failures"].transform("sum")
    rows["ip_failures"] = rows.groupby(["window", "source_ip"])["failures"].transform("sum")
    rows["ip_events"] = rows.groupby(["window", "source_ip"])["events"].transform("sum")
    rows["hour"] = rows["window"].dt.hour
    return rows


def load_csv(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame["id"] = np.arange(1, len(frame) + 1)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    return frame


class Detector:
    def __init__(self, reference: pd.DataFrame) -> None:
        train = build_features(reference)[FEATURES]
        self.model = IsolationForest(**PARAMS).fit(train)
        self.threshold = float(np.quantile(-self.model.score_samples(train), THRESHOLD_QUANTILE))

    def score(self, events: pd.DataFrame) -> pd.DataFrame:
        rows = build_features(events)
        rows["score"] = -self.model.score_samples(rows[FEATURES])
        rows["anomaly"] = rows["score"] > self.threshold
        return rows


def rule_hits(events: pd.DataFrame, configs: dict) -> dict[int, set[str]]:
    hits: dict[int, set[str]] = {}
    for found in rules_engine.detect(events, configs):
        for event_id in found.event_ids:
            hits.setdefault(event_id, set()).add(found.rule_id)
    return hits


def matched(event_ids: list, hits: dict[int, set[str]]) -> list[str]:
    return sorted(set().union(*(hits.get(int(i), set()) for i in event_ids)))


def _metrics(truth: pd.Series, predicted: pd.Series) -> dict:
    tp = int((truth & predicted).sum())
    fp = int((~truth & predicted).sum())
    fn = int((truth & ~predicted).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(precision, 3),
            "recall": round(recall, 3), "f1": round(f1, 3)}


def evaluate(detector: Detector, labeled: pd.DataFrame, configs: dict) -> dict:
    """Compare modèle et règles sur le même jeu étiqueté (unité : fenêtre compte/IP)."""
    rows = detector.score(labeled)
    labels = dict(zip(labeled["id"], labeled["label"]))
    scenario = rows["event_ids"].map(
        lambda ids: next((labels[i] for i in ids if labels[i] != "normal"), "normal"))
    truth = scenario != "normal"
    hits = rule_hits(labeled, configs)
    by_rules = rows["event_ids"].map(lambda ids: bool(matched(ids, hits)))
    per_scenario = {
        name: {"windows": int((scenario == name).sum()),
               "found_by_model": int(rows.loc[scenario == name, "anomaly"].sum()),
               "found_by_rules": int(by_rules[scenario == name].sum())}
        for name in sorted(set(scenario[truth]))
    }
    return {
        "windows": len(rows), "suspicious_windows": int(truth.sum()),
        "threshold": round(detector.threshold, 4), "window": WINDOW, "features": FEATURES,
        "parameters": PARAMS, "model": _metrics(truth, rows["anomaly"]),
        "rules": _metrics(truth, by_rules), "per_scenario": per_scenario,
    }


def dataset_version(*paths: Path) -> str:
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]
