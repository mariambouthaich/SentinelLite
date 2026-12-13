from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import current_user
from app.core.database import get_db
from app.models import Alert, User
from app.schemas.alert import AlertDetail, AlertPage, AlertPatch, AlertStatus, Severity
from app.services import audit

router = APIRouter(prefix="/alerts", tags=["alertes"])


def alert_filters(
    severity: Severity | None = None,
    alert_status: AlertStatus | None = Query(None, alias="status"),
    rule_id: str | None = Query(None, max_length=8),
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> list:
    """Filtres partagés par la liste et l'export CSV (date, gravité, type, statut)."""
    conditions = []
    if severity:
        conditions.append(Alert.severity == severity)
    if alert_status:
        conditions.append(Alert.status == alert_status)
    if rule_id:
        conditions.append(Alert.rule_id == rule_id)
    if date_from:
        conditions.append(Alert.occurred_at >= date_from)
    if date_to:
        conditions.append(Alert.occurred_at <= date_to)
    return conditions


@router.get("", response_model=AlertPage)
def list_alerts(
    page: int = Query(1, ge=1, le=100_000),
    page_size: int = Query(20, ge=1, le=200),
    conditions: list = Depends(alert_filters),
    _: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count(Alert.id)).where(*conditions))
    items = db.scalars(select(Alert).where(*conditions)
                       .order_by(Alert.occurred_at.desc(), Alert.id.desc())
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size}


def _get(db: Session, alert_id: int) -> Alert:
    alert = db.scalar(select(Alert).options(selectinload(Alert.events)).where(Alert.id == alert_id))
    if alert is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Alerte introuvable.")
    return alert


@router.get("/{alert_id}", response_model=AlertDetail)
def get_alert(alert_id: int, _: User = Depends(current_user), db: Session = Depends(get_db)):
    return _get(db, alert_id)


@router.patch("/{alert_id}", response_model=AlertDetail)
def update_alert(alert_id: int, body: AlertPatch, user: User = Depends(current_user),
                 db: Session = Depends(get_db)):
    alert = _get(db, alert_id)
    alert.status = body.status
    audit.record(db, user.id, f"alert_status_{body.status}", "alert", alert.id)
    db.commit()
    return alert
