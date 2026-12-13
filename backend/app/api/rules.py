from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import current_user, require_admin
from app.core.database import get_db
from app.models import Rule, User
from app.schemas.alert import RuleOut, RulePatch
from app.services import audit

router = APIRouter(prefix="/rules", tags=["règles"])


@router.get("", response_model=list[RuleOut])
def list_rules(_: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Rule).order_by(Rule.id)).all()


@router.patch("/{rule_id}", response_model=RuleOut)
def update_rule(rule_id: str, body: RulePatch, admin: User = Depends(require_admin),
                db: Session = Depends(get_db)):
    rule = db.get(Rule, rule_id)
    if rule is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Règle introuvable.")
    if body.enabled is not None:
        rule.enabled = body.enabled
    if body.threshold_config is not None:
        config = {**rule.threshold_config, **body.threshold_config}
        hours = {"start_hour", "end_hour"}
        valid = set(config) == set(rule.threshold_config) and all(
            (0 <= v <= 24) if k in hours else (1 <= v <= 10_000) for k, v in config.items())
        if not valid or ("start_hour" in config and config["start_hour"] >= config["end_hour"]):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Paramètres de règle invalides.")
        rule.threshold_config = config
    audit.record(db, admin.id, "rule_update", "rule", rule.id)
    db.commit()
    return rule
