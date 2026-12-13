import os
from pathlib import Path

# Les tests utilisent une base PostgreSQL dédiée, jamais la base de développement.
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL", "postgresql+psycopg://sentinel:sentinel_dev@localhost:5432/sentinellite_test")
os.environ["SECRET_KEY"] = "cle-de-test-uniquement-0123456789abcdef0123456789"

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.core.database import SessionLocal, engine  # noqa: E402
from app.core.ratelimit import login_limiter  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402

BACKEND = Path(__file__).resolve().parents[1]
DATA = BACKEND.parent / "data"
PASSWORD = "MotDePasse-de-test-1"
HASH = hash_password(PASSWORD)


@pytest.fixture(scope="session", autouse=True)
def schema():
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "alembic"))
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
    command.upgrade(config, "head")


@pytest.fixture(autouse=True)
def clean_db(schema):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users, events, alerts, alert_events, audit_logs, "
                          "model_runs, anomaly_scores RESTART IDENTITY CASCADE"))
    login_limiter.reset()


@pytest.fixture
def db():
    with SessionLocal() as session:
        yield session


def make_client(email: str, role: str) -> TestClient:
    with SessionLocal() as session:
        session.add(User(email=email, password_hash=HASH, role=role))
        session.commit()
    client = TestClient(app)
    token = client.post("/auth/login", json={"email": email, "password": PASSWORD}).json()["access_token"]
    client.cookies.clear()
    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.fixture
def analyst():
    return make_client("analyste@example.test", "analyst")


@pytest.fixture
def admin():
    return make_client("admin@example.test", "admin")


@pytest.fixture
def anonymous():
    return TestClient(app)


def upload(client, name: str, content: bytes | None = None):
    content = (DATA / name).read_bytes() if content is None else content
    return client.post("/events/import", files={"file": (name, content)})
