"""Gestion des comptes, réservée à l'administrateur."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.database import get_db
from app.core.security import hash_password
from app.models import User
from app.schemas.auth import UserCreate, UserOut
from app.services import audit

router = APIRouter(prefix="/users", tags=["administration"])


@router.get("", response_model=list[UserOut])
def list_users(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.id)).all()


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(body: UserCreate, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    if len(body.password.encode()) > 72:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Mot de passe trop long.")
    email = body.email.lower()
    if db.scalar(select(User.id).where(func.lower(User.email) == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Ce compte existe déjà.")
    user = User(email=email, password_hash=hash_password(body.password), role=body.role)
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ce compte existe déjà.") from None
    audit.record(db, admin.id, "user_create", "user", user.id)
    db.commit()
    return user
