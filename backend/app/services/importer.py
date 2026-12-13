"""Lecture, validation et normalisation d'un fichier CSV ou JSON."""
import csv
import hashlib
import io
import json

from pydantic import ValidationError
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import Event
from app.schemas.event import EventIn, ImportReport, RowError

REQUIRED = ("timestamp", "source_ip", "username", "event_type", "status")
MAX_ERRORS = 100
MAX_EXTRA_FIELDS = 20
BATCH = 1000


class ImportRejected(Exception):
    """Le fichier entier est refusé (format, encodage, taille)."""


def parse(filename: str, content: bytes, max_rows: int) -> list[tuple[int, object]]:
    name = filename.lower()
    if not name.endswith((".csv", ".json")):
        raise ImportRejected("Extension non autorisée : .csv ou .json attendu.")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ImportRejected("Le fichier doit être encodé en UTF-8.") from None
    if "\x00" in text:
        raise ImportRejected("Fichier binaire refusé.")
    if not text.strip():
        raise ImportRejected("Le fichier est vide.")

    if name.endswith(".json"):
        try:
            data = json.loads(text)
        except (json.JSONDecodeError, RecursionError):
            raise ImportRejected("JSON mal formé.") from None
        if not isinstance(data, list):
            raise ImportRejected("Le JSON doit être un tableau d'événements.")
        rows = list(enumerate(data, start=1))
    else:
        try:
            reader = csv.DictReader(io.StringIO(text), strict=True)
            missing = [f for f in REQUIRED if f not in (reader.fieldnames or [])]
            if missing:
                raise ImportRejected(f"Colonnes manquantes : {', '.join(missing)}.")
            rows = [(reader.line_num, row) for row in reader]
        except csv.Error:
            raise ImportRejected("CSV mal formé.") from None

    if len(rows) > max_rows:
        raise ImportRejected(f"Trop de lignes (maximum {max_rows}).")
    return rows


def fingerprint(event: EventIn) -> str:
    key = "|".join([event.timestamp.isoformat(), event.source_ip, event.username,
                    event.event_type, event.status, event.source])
    return hashlib.sha256(key.encode()).hexdigest()


def _clean(value: object) -> str:
    return str(value).replace("\x00", "")[:200]


def import_events(db: Session, filename: str, content: bytes, max_rows: int) -> ImportReport:
    rows = parse(filename, content, max_rows)
    errors: list[RowError] = []
    valid: dict[str, dict] = {}
    invalid = duplicates = 0

    for line, raw in rows:
        try:
            if not isinstance(raw, dict):
                raise ValueError("objet attendu")
            data = {k: v for k, v in raw.items() if k in EventIn.model_fields and v not in (None, "")}
            event = EventIn.model_validate(data)
        except (ValidationError, ValueError) as exc:
            invalid += 1
            if len(errors) < MAX_ERRORS:
                if isinstance(exc, ValidationError):
                    message = "; ".join(f"{e['loc'][0]} : {e['msg']}" for e in exc.errors())
                else:
                    message = str(exc)
                errors.append(RowError(line=line, message=message))
            continue
        print_ = fingerprint(event)
        if print_ in valid:
            duplicates += 1
            continue
        extra = {_clean(k): _clean(v) for k, v in raw.items()
                 if k not in EventIn.model_fields and k is not None and v not in (None, "")}
        valid[print_] = {
            **event.model_dump(exclude={"source"}),
            "source": event.source.replace("\x00", ""),
            "extra": dict(list(extra.items())[:MAX_EXTRA_FIELDS]),
            "fingerprint": print_,
        }

    imported = 0
    values = list(valid.values())
    for start in range(0, len(values), BATCH):
        stmt = (insert(Event).values(values[start:start + BATCH])
                .on_conflict_do_nothing(index_elements=["fingerprint"]).returning(Event.id))
        imported += len(db.execute(stmt).all())
    duplicates += len(values) - imported

    return ImportReport(total_rows=len(rows), imported=imported, duplicates=duplicates,
                        invalid=invalid, errors=errors)
