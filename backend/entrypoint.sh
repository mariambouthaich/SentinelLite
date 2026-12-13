#!/bin/sh
# Migrations, comptes de démonstration puis API (un seul processus : la limite de connexion est en mémoire).
set -e
alembic upgrade head
python -m scripts.create_users
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --proxy-headers --forwarded-allow-ips="*"
