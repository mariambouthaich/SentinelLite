import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.alerts import alert_filters
from app.api.deps import current_user
from app.core.database import get_db
from app.models import Alert, User
from app.services import audit

router = APIRouter(prefix="/exports", tags=["exports"])
FIELDS = ["id", "rule_id", "severity", "status", "occurred_at", "group_key", "reason"]


def safe_cell(value: object) -> str:
    """Empêche l'injection de formules à l'ouverture dans un tableur."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


@router.get("/alerts.csv")
def export_alerts(conditions: list = Depends(alert_filters), user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for alert in db.scalars(select(Alert).where(*conditions).order_by(Alert.occurred_at, Alert.id)):
        writer.writerow([safe_cell(getattr(alert, f)) for f in FIELDS])
    audit.record(db, user.id, "alerts_export", "file", "alerts.csv")
    db.commit()
    return Response(buffer.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="alerts.csv"'})
