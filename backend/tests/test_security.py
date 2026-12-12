import pytest

from app.core import security
from app.core.errors import InvalidTokenError


def test_password_hash_round_trip():
    hashed = security.hash_password("Sup3rSecret!")

    assert hashed != "Sup3rSecret!"
    assert security.verify_password("Sup3rSecret!", hashed)
    assert not security.verify_password("other", hashed)
    assert not security.verify_password("Sup3rSecret!", "not-a-hash")


def test_access_token_round_trip(settings):
    token, expires_in = security.create_access_token(user_id="u-1", role="user", settings=settings)

    payload = security.decode_access_token(token, settings)

    assert payload["sub"] == "u-1"
    assert payload["role"] == "user"
    assert expires_in == settings.access_token_expire_minutes * 60


def test_token_signed_with_another_secret_is_rejected(settings):
    token, _ = security.create_access_token(user_id="u-1", role="user", settings=settings)
    other = settings.model_copy(update={"jwt_secret_key": "x" * 40})

    with pytest.raises(InvalidTokenError):
        security.decode_access_token(token, other)


def test_opaque_tokens_are_unique_and_hash_deterministically():
    first, second = security.generate_opaque_token(), security.generate_opaque_token()

    assert first != second
    assert security.hash_token(first) == security.hash_token(first)
    assert security.hash_token(first) != first
