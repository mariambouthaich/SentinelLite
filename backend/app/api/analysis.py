from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models import AnomalyScore, ModelRun, User
from app.services import audit
from app.services.alerts import run_rules
from app.services.ml import run_model

router = APIRouter(prefix="/analysis", tags=["analyse"])


@router.post("/run")
def run_analysis(ml: bool = False, user: User = Depends(current_user), db: Session = Depends(get_db)):
    result = run_rules(db)
    if ml:
        result["ml"] = run_model(db)
    audit.record(db, user.id, "analysis_run_ml" if ml else "analysis_run", "events",
                 result["events_analyzed"])
    db.commit()
    return result


@router.get("/anomalies")
def latest_anomalies(_: User = Depends(current_user), db: Session = Depends(get_db)):
    """Dernière exécution du modèle. Le score sert au tri : ce n'est pas une preuve d'attaque."""
    run = db.scalar(select(ModelRun).order_by(ModelRun.id.desc()).limit(1))
    if run is None:
        return {"run": None, "items": []}
    items = db.scalars(select(AnomalyScore).where(AnomalyScore.run_id == run.id)
                       .order_by(AnomalyScore.score.desc(), AnomalyScore.id).limit(200)).all()
    return {
        "run": {"id": run.id, "model_name": run.model_name, "dataset_version": run.dataset_version,
                "metrics": run.metrics, "created_at": run.created_at},
        "items": [{"id": a.id, "window_start": a.window_start, "username": a.username,
                   "source_ip": a.source_ip, "score": a.score, "features": a.features,
                   "matched_rules": a.matched_rules} for a in items],
    }
