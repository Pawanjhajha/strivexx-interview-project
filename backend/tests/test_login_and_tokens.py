from datetime import timedelta

from sqlalchemy import select

from app.core import clock, security
from app.models import RefreshToken, User


def test_login_returns_token_pair_and_stores_refresh_token_hashed(tokens, db):
    assert tokens["token_type"] == "bearer"
    assert tokens["expires_in"] == 15 * 60

    stored = db.scalars(select(RefreshToken)).all()
    assert len(stored) == 1
    assert stored[0].token_hash == security.hash_token(tokens["refresh_token"])
    assert stored[0].token_hash != tokens["refresh_token"]
    assert stored[0].expires_at - clock.utcnow() > timedelta(days=6, hours=23)


def test_login_failure_is_indistinguishable_for_unknown_email_and_wrong_password(register, login):
    register()

    wrong_password = login(password="Wrong-pass1")
    unknown_email = login(email="nobody@example.com")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
    assert wrong_password.json()["error"]["message"] == "Invalid email or password."


def test_refresh_rotates_token_and_rejects_the_old_one(client, tokens):
    first = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})

    assert first.status_code == 200
    assert first.json()["refresh_token"] != tokens["refresh_token"]

    replay = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert replay.status_code == 401


def test_reusing_a_rotated_refresh_token_revokes_the_whole_session(client, tokens):
    rotated = client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    ).json()

    client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})

    current = client.post("/api/v1/auth/refresh", json={"refresh_token": rotated["refresh_token"]})
    assert current.status_code == 401


def test_logout_invalidates_refresh_token(client, tokens):
    logout = client.post("/api/v1/auth/logout", json={"refresh_token": tokens["refresh_token"]})
    assert logout.status_code == 204

    refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert refresh.status_code == 401


def test_logout_is_idempotent_for_unknown_tokens(client):
    response = client.post("/api/v1/auth/logout", json={"refresh_token": "x" * 40})

    assert response.status_code == 204


def test_expired_refresh_token_is_rejected(client, tokens, monkeypatch):
    later = clock.utcnow() + timedelta(days=8)
    monkeypatch.setattr(clock, "utcnow", lambda: later)

    response = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})

    assert response.status_code == 401


def test_protected_endpoint_requires_a_valid_access_token(client, tokens, auth_header, settings):
    assert client.get("/api/v1/users/me").status_code == 401

    ok = client.get("/api/v1/users/me", headers=auth_header(tokens["access_token"]))
    assert ok.status_code == 200
    assert ok.json()["email"] == "jane@example.com"

    tampered = tokens["access_token"][:-3] + "abc"
    assert client.get("/api/v1/users/me", headers=auth_header(tampered)).status_code == 401

    refresh_as_bearer = auth_header(tokens["refresh_token"])
    assert client.get("/api/v1/users/me", headers=refresh_as_bearer).status_code == 401


def test_expired_access_token_is_rejected(client, tokens, db, auth_header, settings):
    user = db.scalar(select(User))
    long_ago = clock.utcnow() - timedelta(hours=1)
    expired, _ = security.create_access_token(
        user_id=str(user.id), role=user.role, settings=settings, now=long_ago
    )

    response = client.get("/api/v1/users/me", headers=auth_header(expired))

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_token"
