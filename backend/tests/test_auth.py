from datetime import datetime, timedelta, timezone

import jwt
import pytest
from pydantic import ValidationError

from app.config import Settings, get_settings
from app.services.auth_service import create_access_token


def login(client, email):
    return client.post("/api/auth/login", json={"email": email})


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def assert_unauthorized(response):
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert "detail" in response.json()


# ---------- login ----------

def test_login_creates_user_and_returns_token(client):
    response = login(client, "new@example.com")

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "new@example.com"
    assert isinstance(body["user"]["id"], int)
    assert body["user"]["created_at"]


def test_login_twice_returns_same_user(client):
    first = login(client, "repeat@example.com").json()
    second = login(client, "repeat@example.com").json()

    assert first["user"]["id"] == second["user"]["id"]


def test_login_normalizes_email(client):
    messy = login(client, "  User@Example.COM ").json()
    clean = login(client, "user@example.com").json()

    assert messy["user"]["email"] == "user@example.com"
    assert messy["user"]["id"] == clean["user"]["id"]


@pytest.mark.parametrize("payload", [{"email": "not-an-email"}, {"email": ""}, {}])
def test_login_rejects_invalid_email(client, payload):
    response = client.post("/api/auth/login", json=payload)

    assert response.status_code == 422


def test_login_rejects_missing_body(client):
    response = client.post("/api/auth/login")

    assert response.status_code == 422


def test_token_claims(client):
    token = login(client, "claims@example.com").json()["access_token"]
    settings = get_settings()

    claims = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])

    assert isinstance(claims["sub"], str)
    assert claims["exp"] - claims["iat"] == 10080 * 60  # 7 days


# ---------- /me ----------

def test_me_returns_current_user(client):
    body = login(client, "me@example.com").json()

    response = client.get("/api/auth/me", headers=auth_header(body["access_token"]))

    assert response.status_code == 200
    assert response.json() == body["user"]


def test_me_without_header(client):
    assert_unauthorized(client.get("/api/auth/me"))


def test_me_with_non_bearer_scheme(client):
    token = login(client, "scheme@example.com").json()["access_token"]

    assert_unauthorized(client.get("/api/auth/me", headers={"Authorization": f"Basic {token}"}))


def test_me_with_garbage_token(client):
    assert_unauthorized(client.get("/api/auth/me", headers=auth_header("not.a.jwt")))


def test_me_with_token_signed_by_other_secret(client):
    user_id = login(client, "forged@example.com").json()["user"]["id"]
    now = datetime.now(timezone.utc)
    forged = jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=5)},
        "a-completely-different-secret-that-is-long-enough",
        algorithm="HS256",
    )

    assert_unauthorized(client.get("/api/auth/me", headers=auth_header(forged)))


def test_me_with_expired_token(client):
    user_id = login(client, "expired@example.com").json()["user"]["id"]
    settings = get_settings()
    past = datetime.now(timezone.utc) - timedelta(days=8)
    expired = jwt.encode(
        {"sub": str(user_id), "iat": past, "exp": past + timedelta(days=7)},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )

    assert_unauthorized(client.get("/api/auth/me", headers=auth_header(expired)))


def test_me_with_token_for_unknown_user(client):
    token = create_access_token(999_999_999)

    assert_unauthorized(client.get("/api/auth/me", headers=auth_header(token)))


def test_me_with_non_numeric_subject(client):
    settings = get_settings()
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {"sub": "abc", "iat": now, "exp": now + timedelta(minutes=5)},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )

    assert_unauthorized(client.get("/api/auth/me", headers=auth_header(token)))


# ---------- settings ----------

def test_short_secret_is_refused_without_printing_it():
    with pytest.raises(ValidationError, match="at least 32 characters") as error:
        Settings(jwt_secret="do-not-print")
    assert "do-not-print" not in str(error.value)
