from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import Event, User
from app.schemas.event import EventPage, ImportReport
from app.services import audit
from app.services.importer import ImportRejected, import_events

router = APIRouter(prefix="/events", tags=["événements"])


@router.post("/import", response_model=ImportReport)
def import_file(file: UploadFile = File(...), user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    settings = get_settings()
    content = file.file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "Fichier trop volumineux.")
    try:
        report = import_events(db, file.filename or "", content, settings.max_import_rows)
    except ImportRejected as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from None
    audit.record(db, user.id, "events_import", "file", file.filename)
    db.commit()
    return report


@router.get("", response_model=EventPage)
def list_events(
    page: int = Query(1, ge=1, le=100_000),
    page_size: int = Query(50, ge=1, le=200),
    username: str | None = Query(None, max_length=64),
    source_ip: str | None = Query(None, max_length=45),
    event_type: str | None = Query(None, max_length=32),
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    _: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    conditions = []
    if username:
        conditions.append(Event.username == username)
    if source_ip:
        conditions.append(Event.source_ip == source_ip)
    if event_type:
        conditions.append(Event.event_type == event_type)
    if date_from:
        conditions.append(Event.timestamp >= date_from)
    if date_to:
        conditions.append(Event.timestamp <= date_to)
    total = db.scalar(select(func.count(Event.id)).where(*conditions))
    items = db.scalars(select(Event).where(*conditions)
                       .order_by(Event.timestamp.desc(), Event.id.desc())
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size}
