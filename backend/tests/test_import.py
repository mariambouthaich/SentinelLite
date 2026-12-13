import json

import pytest

from conftest import upload


def test_import_sample_then_reimport_is_all_duplicates(analyst):
    first = upload(analyst, "sample_logs.csv").json()
    assert first["invalid"] == 0 and first["imported"] == first["total_rows"] > 300
    second = upload(analyst, "sample_logs.csv").json()
    assert second["imported"] == 0 and second["duplicates"] == first["total_rows"]


def test_json_and_csv_give_the_same_events(analyst):
    total = upload(analyst, "sample_logs.csv").json()["imported"]
    report = upload(analyst, "sample_logs.json").json()
    assert report["imported"] == 0 and report["duplicates"] == total


def test_invalid_lines_are_reported_with_line_numbers(analyst):
    report = upload(analyst, "invalid_logs.csv").json()
    assert (report["total_rows"], report["imported"], report["invalid"], report["duplicates"]) == (6, 1, 4, 1)
    assert [e["line"] for e in report["errors"]] == [3, 4, 5, 6]


@pytest.mark.parametrize("name,content", [
    ("a.txt", b"x"), ("a.csv", b""), ("a.csv", b"col1,col2\n1,2\n"), ("a.csv", b"\xff\xfe\x00"),
    ("a.json", b"{oops"), ("a.json", b'{"a":1}'), ("a.json", b"[" * 100_000),
])
def test_bad_files_are_rejected_cleanly(analyst, name, content):
    assert upload(analyst, name, content).status_code == 400


def test_odd_json_rows_do_not_crash(analyst):
    rows = [1, None, [], {"timestamp": 12, "source_ip": ["x"], "username": {}, "event_type": 3, "status": 1},
            {"timestamp": "2026-10-24T09:00:00", "source_ip": "192.0.2.1", "username": "a",
             "event_type": "logout", "status": "success"}]
    report = upload(analyst, "a.json", json.dumps(rows).encode()).json()
    assert report["invalid"] == 5 and report["imported"] == 0


def test_oversized_file_rejected(analyst):
    assert upload(analyst, "big.csv", b"a" * (5 * 1024 * 1024 + 1)).status_code == 413


def test_pagination_and_filters(analyst):
    total = upload(analyst, "sample_logs.csv").json()["imported"]
    page = analyst.get("/events", params={"page_size": 10, "page": 2}).json()
    assert page["total"] == total and len(page["items"]) == 10
    failed = analyst.get("/events", params={"username": "demo_user03", "event_type": "login_failed",
                                            "page_size": 200}).json()
    assert failed["total"] >= 8
    assert all(e["username"] == "demo_user03" and e["event_type"] == "login_failed" for e in failed["items"])
    assert analyst.get("/events", params={"date_from": "2030-01-01T00:00:00Z"}).json()["total"] == 0
    assert analyst.get("/events", params={"page_size": 1000}).status_code == 422
