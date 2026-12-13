"""Génère des journaux d'authentification SYNTHÉTIQUES et reproductibles.

Seules les plages IP réservées à la documentation (RFC 5737) sont utilisées.
Usage : python data/generate_logs.py
"""
from __future__ import annotations

import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ["timestamp", "source_ip", "username", "event_type", "status", "source"]
SOURCE = "synthetic-auth-log"
# Chaque utilisateur se connecte depuis son adresse habituelle.
USERS = {f"demo_user{i:02d}": f"192.0.2.{10 + i}" for i in range(1, 11)}


def event(ts: datetime, ip: str, user: str, kind: str, label: str = "normal") -> dict:
    status = "failure" if kind == "login_failed" else "success"
    return {
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_ip": ip,
        "username": user,
        "event_type": kind,
        "status": status,
        "source": SOURCE,
        "label": label,
    }


def normal_activity(rng: random.Random, start: datetime, days: int) -> list[dict]:
    """Journées ordinaires : connexions entre 08h et 18h, rares erreurs de saisie."""
    rows = []
    for day in range(days):
        base = start + timedelta(days=day)
        for user, ip in USERS.items():
            for hour in sorted(rng.sample(range(8, 18), 3)):
                ts = base.replace(hour=hour, minute=rng.randrange(50), second=rng.randrange(60))
                if rng.random() < 0.08:
                    rows.append(event(ts, ip, user, "login_failed"))
                    ts += timedelta(seconds=20)
                rows.append(event(ts, ip, user, "login_success"))
                rows.append(event(ts + timedelta(minutes=rng.randrange(1, 9)), ip, user, "file_access"))
    return rows


def attacks(rng: random.Random, day: datetime) -> list[dict]:
    """Un scénario suspect par règle (R1 à R5)."""
    rows = []
    # R1 : force brute sur un seul compte
    t = day.replace(hour=10, minute=15, second=0)
    for i in range(8):
        rows.append(event(t + timedelta(seconds=25 * i), "203.0.113.50", "demo_user03",
                          "login_failed", "brute_force"))
    # R2 : une même IP essaie plusieurs comptes
    t = day.replace(hour=11, minute=40, second=0)
    for i, user in enumerate(list(USERS)[:6]):
        rows.append(event(t + timedelta(seconds=30 * i), "198.51.100.23", user,
                          "login_failed", "password_spraying"))
    # R3 : connexion réussie depuis une adresse jamais vue
    rows.append(event(day.replace(hour=14, minute=5, second=12), "203.0.113.77", "demo_user07",
                      "login_success", "new_context"))
    # R4 : activité de nuit
    t = day.replace(hour=2, minute=30, second=0)
    for i, kind in enumerate(["login_success", "file_access", "file_access"]):
        rows.append(event(t + timedelta(minutes=i), USERS["demo_user05"], "demo_user05",
                          kind, "off_hours"))
    # R5 : rafale d'événements
    t = day.replace(hour=16, minute=20, second=0)
    for i in range(45):
        rows.append(event(t + timedelta(seconds=i), USERS["demo_user09"], "demo_user09",
                          "file_access", "burst"))
    return rows


def build(seed: int, start: datetime, days: int, with_attacks: bool) -> list[dict]:
    rng = random.Random(seed)
    rows = normal_activity(rng, start, days)
    if with_attacks:
        rows += attacks(rng, start + timedelta(days=days - 1))
    return sorted(rows, key=lambda r: (r["timestamp"], r["source_ip"], r["username"]))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    utc = timezone.utc
    demo = build(42, datetime(2026, 10, 19, tzinfo=utc), 5, True)
    write_csv(HERE / "sample_logs.csv", demo, FIELDS)
    (HERE / "sample_logs.json").write_text(
        json.dumps([{k: r[k] for k in FIELDS} for r in demo], indent=1) + "\n", encoding="utf-8")

    # Référence d'entraînement du modèle : période distincte, activité normale uniquement.
    write_csv(HERE / "reference_normal.csv",
              build(7, datetime(2026, 9, 1, tzinfo=utc), 20, False), FIELDS)
    # Jeu d'évaluation étiqueté : autre période, autre graine.
    write_csv(HERE / "eval_logs_labeled.csv",
              build(123, datetime(2026, 11, 2, tzinfo=utc), 10, True), FIELDS + ["label"])

    bad = [
        "timestamp,source_ip,username,event_type,status,source",
        "2026-10-24T09:32:00Z,192.0.2.15,demo_user,login_failed,failure,synthetic-auth-log",
        "date-invalide,192.0.2.15,demo_user,login_failed,failure,synthetic-auth-log",
        "2026-10-24T09:33:00Z,999.1.1.1,demo_user,login_failed,failure,synthetic-auth-log",
        "2026-10-24T09:34:00Z,192.0.2.15,,login_failed,failure,synthetic-auth-log",
        "2026-10-24T09:35:00Z,192.0.2.15,demo_user,type_inconnu,failure,synthetic-auth-log",
        "2026-10-24T09:32:00Z,192.0.2.15,demo_user,login_failed,failure,synthetic-auth-log",
    ]
    (HERE / "invalid_logs.csv").write_text("\n".join(bad) + "\n", encoding="utf-8")
    print(f"sample_logs: {len(demo)} événements")


if __name__ == "__main__":
    main()
