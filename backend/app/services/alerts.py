"""Transforme les détections en alertes, sans créer de doublons quand on relance l'analyse."""
from sqlalchemy import select, text
from sqlalchemy.orm import Session, selectinload

from app.models import Alert, Event, Rule
from app.services import rules_engine


def run_rules(db: Session) -> dict:
    # Verrou de transaction : deux analyses simultanées ne créent pas la même alerte deux fois.
    db.execute(text("SELECT pg_advisory_xact_lock(727001)"))
    rules = {r.id: r for r in db.scalars(select(Rule).where(Rule.enabled))}
    rows = db.execute(select(Event.id, Event.timestamp, Event.source_ip, Event.username,
                             Event.event_type, Event.status)).all()
    detections = rules_engine.detect(
        rules_engine.to_frame([tuple(r) for r in rows]),
        {rule_id: rule.threshold_config for rule_id, rule in rules.items()})

    existing: dict[tuple[str, str], list[Alert]] = {}
    for alert in db.scalars(select(Alert).options(selectinload(Alert.events))):
        existing.setdefault((alert.rule_id, alert.group_key), []).append(alert)

    created = updated = 0
    for found in detections:
        ids = set(found.event_ids)
        same = next((a for a in existing.get((found.rule_id, found.group_key), [])
                     if ids & {e.id for e in a.events}), None)
        if same is not None:
            if ids <= {e.id for e in same.events}:
                continue
            ids |= {e.id for e in same.events}
        rule = rules[found.rule_id]
        # Chargés avant de créer l'alerte : sinon l'autoflush insère une ligne incomplète.
        events = list(db.scalars(select(Event).where(Event.id.in_(ids))))
        if same is None:
            same = Alert(rule_id=rule.id, group_key=found.group_key, severity=rule.severity,
                         status="new")
            db.add(same)
            existing.setdefault((found.rule_id, found.group_key), []).append(same)
            created += 1
        else:
            updated += 1
        same.events = events
        same.reason = f"{rule.description} {found.detail}"
        same.occurred_at = found.occurred_at
    db.flush()
    return {"events_analyzed": len(rows), "alerts_created": created, "alerts_updated": updated}
