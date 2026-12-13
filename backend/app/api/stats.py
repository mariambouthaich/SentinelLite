from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models import Alert, Event, User

router = APIRouter(prefix="/stats", tags=["statistiques"])


@router.get("/overview")
def overview(_: User = Depends(current_user), db: Session = Depends(get_db)):
    def grouped(column) -> dict:
        return {k: v for k, v in db.execute(select(column, func.count()).group_by(column))}

    day = func.date(func.timezone("UTC", Event.timestamp))
    return {
        "events_total": db.scalar(select(func.count(Event.id))),
        "failed_logins": db.scalar(select(func.count(Event.id)).where(Event.event_type == "login_failed")),
        "alerts_total": db.scalar(select(func.count(Alert.id))),
        "alerts_open": db.scalar(select(func.count(Alert.id)).where(Alert.status != "resolved")),
        "alerts_by_severity": grouped(Alert.severity),
        "alerts_by_status": grouped(Alert.status),
        "alerts_by_rule": grouped(Alert.rule_id),
        "events_by_day": [{"day": str(d), "count": c} for d, c in
                          db.execute(select(day, func.count()).group_by(day).order_by(day))],
    }
