import uuid
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import OneTimeToken
from app.models.enums import TokenPurpose


class OneTimeTokenRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, token: OneTimeToken) -> OneTimeToken:
        self._session.add(token)
        self._session.flush()
        return token

    def get_by_hash(self, token_hash: str, purpose: TokenPurpose) -> OneTimeToken | None:
        return self._session.scalar(
            select(OneTimeToken)
            .where(OneTimeToken.token_hash == token_hash, OneTimeToken.purpose == purpose.value)
            .with_for_update()
        )

    def invalidate_unused(self, user_id: uuid.UUID, purpose: TokenPurpose, now: datetime) -> None:
        self._session.execute(
            update(OneTimeToken)
            .where(
                OneTimeToken.user_id == user_id,
                OneTimeToken.purpose == purpose.value,
                OneTimeToken.used_at.is_(None),
            )
            .values(used_at=now)
        )
