import jwt
from fastapi import Cookie, Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models import User

COOKIE = "sentinel_session"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def current_user(
    request: Request,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
    sentinel_session: str | None = Cookie(default=None),
    x_requested_with: str | None = Header(default=None),
) -> User:
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentification requise.",
                                 headers={"WWW-Authenticate": "Bearer"})
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:]
    elif sentinel_session:
        token = sentinel_session
        # Protection CSRF : un autre site ne peut pas ajouter cet en-tête sans pré-vérification CORS.
        if request.method not in SAFE_METHODS and x_requested_with != "sentinellite":
            raise HTTPException(status.HTTP_403_FORBIDDEN, "En-tête de requête manquant.")
    else:
        raise unauthorized
    try:
        payload = decode_token(token)
        user = db.get(User, int(payload["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise unauthorized from None
    if user is None or user.token_version != payload["ver"]:
        raise unauthorized
    return user


def require_admin(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Rôle administrateur requis.")
    return user
