from conftest import DATA, upload

from app.ml import anomaly
from scripts.evaluate_model import CONFIGS


def evaluate():
    detector = anomaly.Detector(anomaly.load_csv(DATA / "reference_normal.csv"))
    return anomaly.evaluate(detector, anomaly.load_csv(DATA / "eval_logs_labeled.csv"), CONFIGS)


def test_results_are_reproducible():
    assert evaluate() == evaluate()


def test_metrics_are_coherent():
    result = evaluate()
    for key in ("model", "rules"):
        m = result[key]
        assert m["tp"] + m["fn"] == result["suspicious_windows"]
        assert 0 <= m["f1"] <= 1
    assert result["model"]["tp"] > 0
    assert result["rules"]["recall"] == 1.0


def test_model_results_are_separate_from_rule_alerts(analyst):
    upload(analyst, "sample_logs.csv")
    assert analyst.get("/analysis/anomalies").json() == {"run": None, "items": []}
    result = analyst.post("/analysis/run", params={"ml": True}).json()
    assert result["alerts_created"] == 5 and result["ml"]["anomalies"] > 0
    body = analyst.get("/analysis/anomalies").json()
    assert body["run"]["model_name"] == "IsolationForest" and body["run"]["dataset_version"]
    assert len(body["items"]) == result["ml"]["anomalies"]
    assert analyst.get("/alerts").json()["total"] == 5  # le modèle ne crée pas d'alerte


def test_model_on_empty_database(analyst):
    assert analyst.post("/analysis/run", params={"ml": True}).json()["ml"]["anomalies"] == 0
