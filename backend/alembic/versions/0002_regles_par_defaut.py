"""Règles de détection R1 à R5 (seuils de démonstration, modifiables).

Revision ID: 0002
Revises: 0001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

rules = sa.table(
    "rules", sa.column("id"), sa.column("name"), sa.column("description"), sa.column("severity"),
    sa.column("enabled", sa.Boolean), sa.column("threshold_config", postgresql.JSONB),
)

DEFAULTS = [
    ("R1", "Échecs répétés", "Plusieurs échecs de connexion sur une courte période.", "high",
     {"min_failures": 5, "window_minutes": 5}),
    ("R2", "Plusieurs comptes", "Activité pouvant correspondre à une tentative automatisée.", "high",
     {"min_accounts": 3, "window_minutes": 10}),
    ("R3", "Nouveau contexte", "Contexte inhabituel par rapport aux données de démonstration.", "medium",
     {"min_history": 5}),
    ("R4", "Activité hors plage", "Activité hors des horaires de référence (heures UTC).", "low",
     {"start_hour": 7, "end_hour": 20}),
    ("R5", "Rafale d'événements", "Pic d'activité nécessitant une vérification.", "medium",
     {"max_events": 30, "window_seconds": 60}),
]


def upgrade() -> None:
    op.bulk_insert(rules, [
        {"id": i, "name": n, "description": d, "severity": s, "enabled": True, "threshold_config": c}
        for i, n, d, s, c in DEFAULTS
    ])


def downgrade() -> None:
    op.execute("DELETE FROM alerts")
    op.execute("DELETE FROM rules")
