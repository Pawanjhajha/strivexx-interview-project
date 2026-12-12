from datetime import timedelta

from app.core import clock


def test_forgot_password_does_not_reveal_whether_the_email_exists(client, register, outbox):
    register()
    outbox.messages.clear()

    known = client.post("/api/v1/auth/forgot-password", json={"email": "jane@example.com"})
    unknown = client.post("/api/v1/auth/forgot-password", json={"email": "ghost@example.com"})

    assert known.status_code == unknown.status_code == 202
    assert known.json() == unknown.json()
    assert [message["to"] for message in outbox.messages] == ["jane@example.com"]


def test_reset_password_changes_credentials_and_revokes_sessions(client, tokens, login, outbox):
    client.post("/api/v1/auth/forgot-password", json={"email": "jane@example.com"})

    reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": outbox.last_token(), "password": "N3w-password!"},
    )

    assert reset.status_code == 200
    assert login(password="Sup3rSecret!").status_code == 401
    assert login(password="N3w-password!").status_code == 200
    stale = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert stale.status_code == 401


def test_reset_token_is_single_use_and_validates_new_password(client, register, outbox):
    register()
    client.post("/api/v1/auth/forgot-password", json={"email": "jane@example.com"})
    token = outbox.last_token()

    weak = client.post("/api/v1/auth/reset-password", json={"token": token, "password": "weak"})
    assert weak.status_code == 422

    payload = {"token": token, "password": "N3w-password!"}
    assert client.post("/api/v1/auth/reset-password", json=payload).status_code == 200
    assert client.post("/api/v1/auth/reset-password", json=payload).status_code == 401


def test_reset_token_expires(client, register, outbox, monkeypatch):
    register()
    client.post("/api/v1/auth/forgot-password", json={"email": "jane@example.com"})
    token = outbox.last_token()
    later = clock.utcnow() + timedelta(minutes=31)
    monkeypatch.setattr(clock, "utcnow", lambda: later)

    response = client.post(
        "/api/v1/auth/reset-password", json={"token": token, "password": "N3w-password!"}
    )

    assert response.status_code == 401


def test_verification_token_cannot_be_used_to_reset_a_password(client, register, outbox):
    register()

    response = client.post(
        "/api/v1/auth/reset-password",
        json={"token": outbox.last_token(), "password": "N3w-password!"},
    )

    assert response.status_code == 401
