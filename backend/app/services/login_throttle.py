import math
from datetime import timedelta

from app.core import clock
from app.core.config import Settings
from app.core.errors import TooManyAttemptsError
from app.repositories.login_attempts import LoginAttemptRepository


class LoginThrottle:
    def __init__(self, attempts: LoginAttemptRepository, settings: Settings) -> None:
        self._attempts = attempts
        self._settings = settings

    def ensure_allowed(self, *, email: str, ip_address: str) -> None:
        now = clock.utcnow()
        window = timedelta(minutes=self._settings.login_attempt_window_minutes)
        since = now - window

        blocked_until = []
        if (
            self._attempts.count_for_email_since(email, since)
            >= self._settings.login_max_failed_attempts_per_email
        ):
            blocked_until.append(self._attempts.oldest_for_email_since(email, since))
        if (
            self._attempts.count_for_ip_since(ip_address, since)
            >= self._settings.login_max_failed_attempts_per_ip
        ):
            blocked_until.append(self._attempts.oldest_for_ip_since(ip_address, since))

        if not blocked_until:
            return

        unblock_at = max(oldest + window for oldest in blocked_until if oldest is not None)
        retry_after = max(1, math.ceil((unblock_at - now).total_seconds()))
        raise TooManyAttemptsError(
            "Too many failed login attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    def record_failure(self, *, email: str, ip_address: str) -> None:
        self._attempts.add(email=email, ip_address=ip_address, at=clock.utcnow())

    def reset(self, *, email: str) -> None:
        self._attempts.clear_for_email(email)
