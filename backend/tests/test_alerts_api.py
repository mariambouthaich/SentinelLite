import csv
import io
from collections import Counter

from app.api.exports import safe_cell
from conftest import upload


def analyse(client):
    upload(client, "sample_logs.csv")
    return client.post("/analysis/run").json()


def all_alerts(client, **params):
    return client.get("/alerts", params={"page_size": 200, **params}).json()["items"]


def test_demo_dataset_triggers_exactly_one_alert_per_scenario(analyst):
    result = analyse(analyst)
    alerts = all_alerts(analyst)
    assert Counter(a["rule_id"] for a in alerts) == {"R1": 1, "R2": 1, "R3": 1, "R4": 1, "R5": 1}
    assert result["alerts_created"] == 5


def test_rerun_is_reproducible_and_keeps_status(analyst):
    analyse(analyst)
    first = all_alerts(analyst)
    analyst.patch(f"/alerts/{first[0]['id']}", json={"status": "resolved"})
    again = analyst.post("/analysis/run").json()
    assert (again["alerts_created"], again["alerts_updated"]) == (0, 0)
    assert analyst.get(f"/alerts/{first[0]['id']}").json()["status"] == "resolved"


def test_new_events_extend_the_same_alert(analyst):
    header = "timestamp,source_ip,username,event_type,status\n"
    line = "2026-10-20T10:00:{:02d}Z,192.0.2.9,bob,login_failed,failure\n"
    upload(analyst, "a.csv", (header + "".join(line.format(i) for i in range(5))).encode())
    analyst.post("/analysis/run")
    upload(analyst, "b.csv", (header + "".join(line.format(i) for i in range(5, 8))).encode())
    result = analyst.post("/analysis/run").json()
    assert (result["alerts_created"], result["alerts_updated"]) == (0, 1)
    alert = all_alerts(analyst)[0]
    assert len(analyst.get(f"/alerts/{alert['id']}").json()["events"]) == 8


def test_detail_filters_status_and_stats(analyst):
    analyse(analyst)
    high = all_alerts(analyst, severity="high")
    assert {a["rule_id"] for a in high} == {"R1", "R2"}
    r1 = all_alerts(analyst, rule_id="R1")[0]
    detail = analyst.get(f"/alerts/{r1['id']}").json()
    assert len(detail["events"]) == 8 and "8 échecs" in detail["reason"]
    assert analyst.patch(f"/alerts/{r1['id']}", json={"status": "in_progress"}).status_code == 200
    assert [a["id"] for a in all_alerts(analyst, status="in_progress")] == [r1["id"]]
    assert all_alerts(analyst, date_from="2030-01-01T00:00:00Z") == []
    assert analyst.patch(f"/alerts/{r1['id']}", json={"status": "autre"}).status_code == 422
    assert analyst.get("/alerts/999999").status_code == 404
    stats = analyst.get("/stats/overview").json()
    assert stats["alerts_total"] == 5 and stats["alerts_open"] == 5
    assert stats["events_total"] == sum(d["count"] for d in stats["events_by_day"])


def test_export_respects_filters(analyst):
    analyse(analyst)
    response = analyst.get("/exports/alerts.csv", params={"severity": "high"})
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert response.headers["content-type"].startswith("text/csv")
    assert len(rows) == 2 and {r["severity"] for r in rows} == {"high"}


def test_csv_formula_injection_is_neutralised():
    assert safe_cell("=1+1") == "'=1+1" and safe_cell("@x") == "'@x" and safe_cell("ok") == "ok"


def test_rules_admin_only_and_audit(analyst, admin):
    body = {"threshold_config": {"min_failures": 20}}
    assert analyst.patch("/rules/R1", json=body).status_code == 403
    assert analyst.get("/audit").status_code == 403
    assert admin.patch("/rules/R1", json={"threshold_config": {"inconnu": 1}}).status_code == 422
    try:
        assert admin.patch("/rules/R1", json=body).status_code == 200
        analyse(analyst)
        assert all_alerts(analyst, rule_id="R1") == []
        actions = {a["action"] for a in admin.get("/audit").json()}
        assert {"rule_update", "events_import", "analysis_run", "login"} <= actions
    finally:
        admin.patch("/rules/R1", json={"threshold_config": {"min_failures": 5}})
