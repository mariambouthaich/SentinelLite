import csv
import ipaddress
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
DOC_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]


def rows(name):
    with (DATA / name).open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_sample_has_required_fields_and_documentation_ips():
    data = rows("sample_logs.csv")
    assert len(data) > 300
    for row in data:
        assert all(row[f] for f in ("timestamp", "source_ip", "username", "event_type", "status"))
        assert any(ipaddress.ip_address(row["source_ip"]) in n for n in DOC_NETS)


def test_eval_set_contains_every_scenario():
    labels = {r["label"] for r in rows("eval_logs_labeled.csv")}
    assert labels == {"normal", "brute_force", "password_spraying", "new_context", "off_hours", "burst"}


def test_reference_period_is_separate_from_evaluation():
    assert max(r["timestamp"] for r in rows("reference_normal.csv")) < \
        min(r["timestamp"] for r in rows("eval_logs_labeled.csv"))
