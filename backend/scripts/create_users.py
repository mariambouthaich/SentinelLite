"""Crée les comptes de démonstration à partir de variables d'environnement.

ADMIN_EMAIL / ADMIN_PASSWORD et ANALYST_EMAIL / ANALYST_PASSWORD
"""
import os
import sys

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import User
from app.schemas.auth import UserCreate


def main() -> int:
    created = 0
    with SessionLocal() as db:
        for prefix, role in (("ADMIN", "admin"), ("ANALYST", "analyst")):
            email = os.getenv(f"{prefix}_EMAIL", "").strip().lower()
            password = os.getenv(f"{prefix}_PASSWORD", "")
            if not email or not password:
                continue
            try:
                UserCreate(email=email, password=password, role=role)
            except ValueError:
                print(f"{prefix} : e-mail invalide ou mot de passe hors limites (10 à 72 caractères).")
                return 1
            if db.scalar(select(User.id).where(User.email == email)):
                print(f"{email} existe déjà.")
                continue
            db.add(User(email=email, password_hash=hash_password(password), role=role))
            created += 1
        db.commit()
    print(f"{created} compte(s) créé(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
