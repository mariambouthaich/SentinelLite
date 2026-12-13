"""Crée .env avec des secrets aléatoires (n'écrase jamais un fichier existant)."""
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
target = ROOT / ".env"
if target.exists():
    sys.exit(".env existe déjà : rien n'a été modifié.")

db_password = secrets.token_hex(16)
values = {
    "POSTGRES_PASSWORD": db_password,
    "SECRET_KEY": secrets.token_hex(32),
    "DATABASE_URL": f"postgresql+psycopg://sentinel:{db_password}@localhost:5432/sentinellite",
    "ADMIN_PASSWORD": secrets.token_urlsafe(14),
    "ANALYST_PASSWORD": secrets.token_urlsafe(14),
}
lines = []
for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
    key = line.split("=", 1)[0]
    lines.append(f"{key}={values[key]}" if key in values else line)
target.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(".env créé. Les mots de passe des comptes de démonstration sont dans ce fichier.")
