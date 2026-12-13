from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.database import get_db
from app.models import AuditLog, User

router = APIRouter(prefix="/audit", tags=["administration"])


@router.get("")
def list_audit(limit: int = Query(100, ge=1, le=500), _: User = Depends(require_admin),
               db: Session = Depends(get_db)):
    rows = db.execute(select(AuditLog, User.email).outerjoin(User, User.id == AuditLog.user_id)
                      .order_by(AuditLog.id.desc()).limit(limit))
    return [{"id": a.id, "user": email, "action": a.action, "target_type": a.target_type,
             "target_id": a.target_id, "timestamp": a.timestamp} for a, email in rows]
