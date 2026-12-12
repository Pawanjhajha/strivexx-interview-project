from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import LoginAttempt


class LoginAttemptRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, *, email: str, ip_address: str, at: datetime) -> None:
        self._session.add(LoginAttempt(email=email, ip_address=ip_address, created_at=at))
        self._session.flush()

    def count_for_email_since(self, email: str, since: datetime) -> int:
        return self._count(LoginAttempt.email == email, since)

    def count_for_ip_since(self, ip_address: str, since: datetime) -> int:
        return self._count(LoginAttempt.ip_address == ip_address, since)

    def oldest_for_email_since(self, email: str, since: datetime) -> datetime | None:
        return self._oldest(LoginAttempt.email == email, since)

    def oldest_for_ip_since(self, ip_address: str, since: datetime) -> datetime | None:
        return self._oldest(LoginAttempt.ip_address == ip_address, since)

    def clear_for_email(self, email: str) -> None:
        self._session.execute(delete(LoginAttempt).where(LoginAttempt.email == email))

    def _count(self, condition, since: datetime) -> int:
        return (
            self._session.scalar(
                select(func.count())
                .select_from(LoginAttempt)
                .where(condition, LoginAttempt.created_at >= since)
            )
            or 0
        )

    def _oldest(self, condition, since: datetime) -> datetime | None:
        return self._session.scalar(
            select(func.min(LoginAttempt.created_at)).where(
                condition, LoginAttempt.created_at >= since
            )
        )
