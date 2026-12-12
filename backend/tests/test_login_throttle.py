from datetime import timedelta

from app.core import clock


def test_account_is_throttled_after_repeated_failures(register, login):
    register()
    for _ in range(5):
        assert login(password="Wrong-pass1").status_code == 401

    blocked = login()

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "too_many_attempts"
    assert 0 < int(blocked.headers["Retry-After"]) <= 15 * 60


def test_throttle_lifts_after_the_window(register, login, monkeypatch):
    register()
    for _ in range(5):
        login(password="Wrong-pass1")
    assert login().status_code == 429

    later = clock.utcnow() + timedelta(minutes=16)
    monkeypatch.setattr(clock, "utcnow", lambda: later)

    assert login().status_code == 200


def test_successful_login_resets_the_failure_counter(register, login):
    register()
    for _ in range(4):
        login(password="Wrong-pass1")
    assert login().status_code == 200

    for _ in range(4):
        assert login(password="Wrong-pass1").status_code == 401


def test_throttle_does_not_leak_whether_the_account_exists(login):
    for _ in range(5):
        assert login(email="ghost@example.com").status_code == 401

    assert login(email="ghost@example.com").status_code == 429
