"""Moteur de règles déterministe (Pandas). Il ne touche pas à la base : entrée DataFrame, sortie détections."""
from dataclasses import dataclass

import pandas as pd

COLUMNS = ["id", "timestamp", "source_ip", "username", "event_type", "status"]


@dataclass(frozen=True)
class Detection:
    rule_id: str
    group_key: str
    event_ids: tuple[int, ...]
    occurred_at: object
    detail: str


def _episodes(group: pd.DataFrame, window: pd.Timedelta, qualifies) -> list[pd.DataFrame]:
    """Réunit les fenêtres glissantes qui dépassent le seuil ; des fenêtres qui se chevauchent font un seul épisode."""
    group = group.sort_values(["timestamp", "id"]).reset_index(drop=True)
    times = group["timestamp"]
    ends = times.searchsorted(times + window, side="right")
    spans: list[list[int]] = []
    for start, end in enumerate(ends):
        if spans and end <= spans[-1][1]:
            continue
        if qualifies(group, start, int(end)):
            if spans and start < spans[-1][1]:
                spans[-1][1] = int(end)
            else:
                spans.append([start, int(end)])
    return [group.iloc[a:b] for a, b in spans]


def _detection(rule_id: str, key: str, chunk: pd.DataFrame, detail: str) -> Detection:
    return Detection(rule_id, key, tuple(int(i) for i in chunk["id"]),
                     chunk["timestamp"].max().to_pydatetime(), detail)


def r1_repeated_failures(events: pd.DataFrame, cfg: dict) -> list[Detection]:
    failed = events[events.event_type == "login_failed"]
    window, minimum = pd.Timedelta(minutes=cfg["window_minutes"]), cfg["min_failures"]
    out = []
    for user, group in failed.groupby("username"):
        for chunk in _episodes(group, window, lambda g, a, b: b - a >= minimum):
            out.append(_detection("R1", f"user:{user}", chunk,
                                  f"{len(chunk)} échecs pour le compte {user} "
                                  f"(seuil : {minimum} en {cfg['window_minutes']} min)."))
    return out


def r2_many_accounts(events: pd.DataFrame, cfg: dict) -> list[Detection]:
    failed = events[events.event_type == "login_failed"]
    window, minimum = pd.Timedelta(minutes=cfg["window_minutes"]), cfg["min_accounts"]
    out = []
    for ip, group in failed.groupby("source_ip"):
        for chunk in _episodes(group, window,
                               lambda g, a, b: g["username"].iloc[a:b].nunique() >= minimum):
            out.append(_detection("R2", f"ip:{ip}", chunk,
                                  f"L'adresse {ip} a échoué sur {chunk.username.nunique()} comptes "
                                  f"(seuil : {minimum} en {cfg['window_minutes']} min)."))
    return out


def r3_new_context(events: pd.DataFrame, cfg: dict) -> list[Detection]:
    success = events[events.event_type == "login_success"].sort_values(["timestamp", "id"])
    out = []
    for user, group in success.groupby("username"):
        seen: set[str] = set()
        for position, row in enumerate(group.itertuples()):
            if position >= cfg["min_history"] and row.source_ip not in seen:
                out.append(Detection("R3", f"user:{user}|ip:{row.source_ip}", (int(row.id),),
                                     row.timestamp.to_pydatetime(),
                                     f"Connexion de {user} depuis {row.source_ip}, "
                                     f"absente de ses {position} connexions précédentes."))
            seen.add(row.source_ip)
    return out


def r4_off_hours(events: pd.DataFrame, cfg: dict) -> list[Detection]:
    hour = events.timestamp.dt.hour
    outside = events[(hour < cfg["start_hour"]) | (hour >= cfg["end_hour"])]
    out = []
    for (user, day), chunk in outside.groupby(["username", outside.timestamp.dt.date]):
        out.append(_detection("R4", f"user:{user}|day:{day}", chunk,
                              f"{len(chunk)} événement(s) de {user} le {day} hors de la plage "
                              f"{cfg['start_hour']}h-{cfg['end_hour']}h UTC."))
    return out


def r5_burst(events: pd.DataFrame, cfg: dict) -> list[Detection]:
    window, limit = pd.Timedelta(seconds=cfg["window_seconds"]), cfg["max_events"]
    out = []
    for ip, group in events.groupby("source_ip"):
        for chunk in _episodes(group, window, lambda g, a, b: b - a > limit):
            out.append(_detection("R5", f"ip:{ip}", chunk,
                                  f"{len(chunk)} événements depuis {ip} "
                                  f"(seuil : {limit} en {cfg['window_seconds']} s)."))
    return out


RULES = {"R1": r1_repeated_failures, "R2": r2_many_accounts, "R3": r3_new_context,
         "R4": r4_off_hours, "R5": r5_burst}


def to_frame(rows: list) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=COLUMNS)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    return frame


def detect(events: pd.DataFrame, configs: dict[str, dict]) -> list[Detection]:
    if events.empty:
        return []
    found: list[Detection] = []
    for rule_id, cfg in sorted(configs.items()):
        found.extend(RULES[rule_id](events, cfg))
    return found
