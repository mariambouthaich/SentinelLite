from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import COOKIE, current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.ratelimit import login_limiter
from app.core.security import create_token, hash_password, verify_password
from app.models import User
from app.schemas.auth import LoginIn, TokenOut, UserOut
from app.services import audit

router = APIRouter(tags=["authentification"])
# Empreinte factice : même durée de réponse, que le compte existe ou non.
DUMMY_HASH = hash_password("compte-inexistant")


@router.post("/auth/login", response_model=TokenOut)
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    settings = get_settings()
    email = body.email.strip().lower()
    ip = request.client.host if request.client else "?"
    key = f"{ip}|{email}"
    if login_limiter.blocked(key, settings.login_max_failures, settings.login_window_seconds):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Trop d'essais. Réessayez plus tard.",
                            headers={"Retry-After": str(settings.login_window_seconds)})
    user = db.scalar(select(User).where(func.lower(User.email) == email))
    ok = verify_password(body.password, user.password_hash if user else DUMMY_HASH)
    if not (user and ok):
        login_limiter.add(key)
        audit.record(db, user.id if user else None, "login_failed", "user", user.id if user else None)
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Identifiants incorrects.")
    login_limiter.reset(key)
    token = create_token(user.id, user.token_version)
    response.set_cookie(COOKIE, token, httponly=True, samesite="strict", secure=settings.cookie_secure,
                        max_age=settings.access_token_minutes * 60, path="/")
    audit.record(db, user.id, "login", "user", user.id)
    db.commit()
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.token_version += 1  # révoque tous les jetons déjà émis pour ce compte
    audit.record(db, user.id, "logout", "user", user.id)
    db.commit()
    response.delete_cookie(COOKIE, path="/")


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
