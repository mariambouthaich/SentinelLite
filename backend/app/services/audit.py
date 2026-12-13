from sqlalchemy.orm import Session

from app.models import AuditLog


def record(db: Session, user_id: int | None, action: str,
           target_type: str | None = None, target_id: object = None) -> None:
    """Ajoute une ligne d'audit. Ne jamais y mettre de mot de passe ni de jeton."""
    db.add(AuditLog(user_id=user_id, action=action, target_type=target_type,
                    target_id=None if target_id is None else str(target_id)[:64]))
