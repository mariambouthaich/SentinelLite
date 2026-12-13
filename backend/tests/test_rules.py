"""Tests unitaires : une série suspecte déclenche la règle, une activité normale ne la déclenche pas."""
from datetime import datetime, timedelta, timezone

import pytest

from app.services.rules_engine import detect, to_frame

START = datetime(2026, 10, 20, 10, 0, tzinfo=timezone.utc)
CFG = {
    "R1": {"min_failures": 5, "window_minutes": 5},
    "R2": {"min_accounts": 3, "window_minutes": 10},
    "R3": {"min_history": 5},
    "R4": {"start_hour": 7, "end_hour": 20},
    "R5": {"max_events": 30, "window_seconds": 60},
}


def frame(specs):
    """specs : (secondes, ip, utilisateur, type)"""
    return to_frame([(i, START + timedelta(seconds=s), ip, user, kind,
                      "failure" if kind == "login_failed" else "success")
                     for i, (s, ip, user, kind) in enumerate(specs, start=1)])


def run(rule, specs):
    return detect(frame(specs), {rule: CFG[rule]})


def fails(offsets, user="u1", ip="192.0.2.1"):
    return [(s, ip, user, "login_failed") for s in offsets]


@pytest.mark.parametrize("offsets,expected", [
    ([0, 60, 120, 180], 0),                  # 4 échecs
    ([0, 60, 120, 180, 300], 1),             # 5 échecs, exactement 5 minutes
    ([0, 60, 120, 180, 301], 0),             # juste hors fenêtre
    ([0, 1, 2, 3, 4, 5, 6, 7], 1),           # un seul épisode, pas quatre alertes
    ([0, 1, 2, 3, 4, 9000, 9001, 9002, 9003, 9004], 2),
])
def test_r1(offsets, expected):
    assert len(run("R1", fails(offsets))) == expected


def test_r2():
    three = [(i, "198.51.100.1", f"u{i}", "login_failed") for i in range(3)]
    assert len(run("R2", three)) == 1
    assert run("R2", three[:2]) == []
    assert run("R2", fails(range(10))) == []  # un seul compte


def test_r3():
    history = [(i * 100, "192.0.2.1", "u1", "login_success") for i in range(5)]
    assert run("R3", history) == []
    found = run("R3", history + [(999, "203.0.113.9", "u1", "login_success")])
    assert [d.event_ids for d in found] == [(6,)]
    assert run("R3", history[:2] + [(999, "203.0.113.9", "u1", "login_success")]) == []


def test_r4():
    night = -8 * 3600  # 02h00 UTC
    assert len(run("R4", [(night, "192.0.2.1", "u1", "file_access"),
                          (night + 60, "192.0.2.1", "u1", "file_access")])) == 1
    assert run("R4", [(0, "192.0.2.1", "u1", "file_access")]) == []


def test_r5():
    burst = [(i, "192.0.2.1", "u1", "file_access") for i in range(31)]
    assert len(run("R5", burst)) == 1
    assert run("R5", burst[:30]) == []


def test_empty():
    assert detect(to_frame([]), CFG) == []
