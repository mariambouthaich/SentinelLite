"""Exécute le modèle sur les événements stockés et enregistre ses résultats à part des alertes."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.ml import anomaly
from app.models import AnomalyScore, Event, ModelRun, Rule
from app.services.rules_engine import COLUMNS, to_frame


def run_model(db: Session) -> dict:
    data_dir = get_settings().data_dir
    reference, labeled = data_dir / "reference_normal.csv", data_dir / "eval_logs_labeled.csv"
    detector = anomaly.Detector(anomaly.load_csv(reference))
    configs = {r.id: r.threshold_config for r in db.scalars(select(Rule).where(Rule.enabled))}

    metrics = anomaly.evaluate(detector, anomaly.load_csv(labeled), configs)
    run = ModelRun(model_name="IsolationForest",
                   dataset_version=anomaly.dataset_version(reference, labeled), metrics=metrics)
    db.add(run)
    db.flush()

    rows = db.execute(select(*[getattr(Event, c) for c in COLUMNS])).all()
    count = 0
    if rows:
        events = to_frame([tuple(r) for r in rows])
        scores = detector.score(events)
        hits = anomaly.rule_hits(events, configs)
        for row in scores[scores.anomaly].to_dict("records"):
            db.add(AnomalyScore(
                run_id=run.id, window_start=row["window"].to_pydatetime(), username=row["username"],
                source_ip=row["source_ip"], score=round(float(row["score"]), 4),
                features={f: int(row[f]) for f in anomaly.FEATURES},
                matched_rules=anomaly.matched(row["event_ids"], hits)))
            count += 1
    db.flush()
    return {"run_id": run.id, "anomalies": count}
