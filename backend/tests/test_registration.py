from sqlalchemy import select

from app.models import User


def test_register_creates_user_with_hashed_password(client, register, db):
    response = register()

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "jane@example.com"
    assert body["role"] == "user"
    assert body["email_verified"] is False
    assert "password" not in body and "password_hash" not in body

    stored = db.scalar(select(User).where(User.email == "jane@example.com"))
    assert stored.password_hash.startswith("$argon2")
    assert "Sup3rSecret!" not in stored.password_hash


def test_register_rejects_duplicate_email_case_insensitively(register):
    assert register(email="jane@example.com").status_code == 201

    response = register(email="  JANE@Example.com ")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_already_registered"


def test_register_validation_errors_use_consistent_envelope(register):
    response = register(password="short", email="not-an-email")

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert {detail["field"] for detail in error["details"]} == {"email", "password"}


def test_register_requires_letter_and_digit_in_password(register):
    response = register(password="onlyletters")

    assert response.status_code == 422
    assert "letter and one number" in response.json()["error"]["details"][0]["message"]


def test_register_sends_verification_email(register, outbox):
    register()

    assert len(outbox.messages) == 1
    assert outbox.messages[0]["to"] == "jane@example.com"
    assert "http://frontend.test/verify-email?token=" in outbox.messages[0]["body"]
