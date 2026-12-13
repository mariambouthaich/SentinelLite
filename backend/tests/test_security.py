import time

import jwt
import pytest
from fastapi.routing import APIRoute
from sqlalchemy import select

from app.core.config import get_settings
from app.main import app
from app.models import AuditLog, User
from conftest import PASSWORD, upload

PUBLIC = {("/health", "GET"), ("/auth/login", "POST")}


def test_every_route_requires_authentication(anonymous):
    """Parcourt le schéma OpenAPI : une nouvelle route non protégée fait échouer ce test."""
    checked = 0
    for path, operations in app.openapi()["paths"].items():
        for method in operations:
            if (path, method.upper()) in PUBLIC:
                continue
            url = path.replace("{alert_id}", "1").replace("{rule_id}", "R1")
            assert anonymous.request(method.upper(), url).status_code == 401, (method, path)
            checked += 1
    assert checked >= 15


def test_passwords_are_hashed_and_never_logged(analyst, anonymous, db):
    anonymous.post("/auth/login", json={"email": "analyste@example.test", "password": "secret-faux-123"})
    user = db.scalar(select(User))
    assert user.password_hash.startswith("$2b$") and PASSWORD not in user.password_hash
    for log in db.scalars(select(AuditLog)):
        assert "secret-faux-123" not in f"{log.action}{log.target_id}"


def test_validation_errors_do_not_echo_input(anonymous):
    response = anonymous.post("/auth/login", json={"email": "a", "password": "z" * 500})
    assert response.status_code == 422 and "zzzz" not in response.text


def test_expired_token(analyst, anonymous):
    token = jwt.encode({"sub": "1", "ver": 0, "exp": int(time.time()) - 10},
                       get_settings().secret_key, algorithm="HS256")
    assert anonymous.get("/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


@pytest.mark.parametrize("payload", ["' OR '1'='1", "x'; DROP TABLE events; --"])
def test_sql_injection_strings_are_just_data(analyst, payload):
    upload(analyst, "sample_logs.csv")
    assert analyst.get("/events", params={"username": payload}).json()["total"] == 0
    assert analyst.get("/events").json()["total"] > 0


def test_security_headers(anonymous):
    headers = anonymous.get("/health").headers
    assert headers["x-content-type-options"] == "nosniff" and headers["x-frame-options"] == "DENY"
    assert headers["cache-control"] == "no-store"
