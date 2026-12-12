import uuid
from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import clock, security
from app.core.config import Settings
from app.core.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from app.models import OneTimeToken, RefreshToken, User
from app.models.enums import TokenPurpose
from app.repositories.one_time_tokens import OneTimeTokenRepository
from app.repositories.refresh_tokens import RefreshTokenRepository
from app.repositories.users import UserRepository
from app.schemas.auth import TokenPair
from app.services.login_throttle import LoginThrottle
from app.services.mailer import Mailer


class AuthService:
    def __init__(
        self,
        *,
        session: Session,
        users: UserRepository,
        refresh_tokens: RefreshTokenRepository,
        one_time_tokens: OneTimeTokenRepository,
        throttle: LoginThrottle,
        mailer: Mailer,
        settings: Settings,
    ) -> None:
        self._session = session
        self._users = users
        self._refresh_tokens = refresh_tokens
        self._one_time_tokens = one_time_tokens
        self._throttle = throttle
        self._mailer = mailer
        self._settings = settings

    def register(self, *, name: str, email: str, password: str) -> User:
        if self._users.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError()

        user = User(name=name, email=email, password_hash=security.hash_password(password))
        try:
            self._users.add(user)
        except IntegrityError as exc:
            self._session.rollback()
            raise EmailAlreadyRegisteredError() from exc

        verification_token = self._create_one_time_token(
            user, TokenPurpose.EMAIL_VERIFICATION, self._verification_lifetime()
        )
        self._session.commit()
        self._send_verification_email(user, verification_token)
        return user

    def login(self, *, email: str, password: str, ip_address: str) -> TokenPair:
        self._throttle.ensure_allowed(email=email, ip_address=ip_address)

        user = self._users.get_by_email(email)
        if user is None:
            security.verify_against_dummy_hash(password)
        if user is None or not security.verify_password(password, user.password_hash):
            self._throttle.record_failure(email=email, ip_address=ip_address)
            self._session.commit()
            raise InvalidCredentialsError()

        if security.password_needs_rehash(user.password_hash):
            user.password_hash = security.hash_password(password)
        user.last_login_at = clock.utcnow()
        self._throttle.reset(email=email)
        pair = self._issue_token_pair(user, family_id=uuid.uuid4())
        self._session.commit()
        return pair

    def refresh(self, *, refresh_token: str) -> TokenPair:
        now = clock.utcnow()
        record = self._refresh_tokens.get_by_hash(security.hash_token(refresh_token))
        if record is None:
            raise InvalidTokenError()

        if record.revoked_at is not None:
            self._refresh_tokens.revoke_family(record.family_id, now)
            self._session.commit()
            raise InvalidTokenError()

        if record.expires_at <= now:
            raise InvalidTokenError()

        user = self._users.get_by_id(record.user_id)
        if user is None:
            raise InvalidTokenError()

        record.revoked_at = now
        pair = self._issue_token_pair(user, family_id=record.family_id)
        self._session.commit()
        return pair

    def logout(self, *, refresh_token: str) -> None:
        record = self._refresh_tokens.get_by_hash(security.hash_token(refresh_token))
        if record is None:
            return
        self._refresh_tokens.revoke_family(record.family_id, clock.utcnow())
        self._session.commit()

    def authenticate(self, access_token: str) -> User:
        payload = security.decode_access_token(access_token, self._settings)
        try:
            user_id = uuid.UUID(payload["sub"])
        except ValueError as exc:
            raise InvalidTokenError() from exc
        user = self._users.get_by_id(user_id)
        if user is None:
            raise InvalidTokenError()
        return user

    def verify_email(self, *, token: str) -> None:
        record = self._consume_one_time_token(token, TokenPurpose.EMAIL_VERIFICATION)
        user = self._users.get_by_id(record.user_id)
        if user is None:
            raise InvalidTokenError()
        if user.email_verified_at is None:
            user.email_verified_at = clock.utcnow()
        self._session.commit()

    def resend_verification(self, user: User) -> None:
        if user.is_email_verified:
            return
        self._one_time_tokens.invalidate_unused(
            user.id, TokenPurpose.EMAIL_VERIFICATION, clock.utcnow()
        )
        token = self._create_one_time_token(
            user, TokenPurpose.EMAIL_VERIFICATION, self._verification_lifetime()
        )
        self._session.commit()
        self._send_verification_email(user, token)

    def forgot_password(self, *, email: str) -> None:
        user = self._users.get_by_email(email)
        if user is None:
            return
        self._one_time_tokens.invalidate_unused(
            user.id, TokenPurpose.PASSWORD_RESET, clock.utcnow()
        )
        token = self._create_one_time_token(
            user,
            TokenPurpose.PASSWORD_RESET,
            timedelta(minutes=self._settings.password_reset_expire_minutes),
        )
        self._session.commit()
        link = f"{self._settings.frontend_url}/reset-password?token={token}"
        self._mailer.send(
            to=user.email,
            subject="Reset your password",
            body=(
                f"Hi {user.name},\n\nUse the link below to choose a new password. "
                f"It expires in {self._settings.password_reset_expire_minutes} minutes.\n\n{link}"
            ),
        )

    def reset_password(self, *, token: str, new_password: str) -> None:
        record = self._consume_one_time_token(token, TokenPurpose.PASSWORD_RESET)
        user = self._users.get_by_id(record.user_id)
        if user is None:
            raise InvalidTokenError()
        user.password_hash = security.hash_password(new_password)
        self._refresh_tokens.revoke_all_for_user(user.id, clock.utcnow())
        self._session.commit()

    def _issue_token_pair(self, user: User, *, family_id: uuid.UUID) -> TokenPair:
        access_token, expires_in = security.create_access_token(
            user_id=str(user.id), role=user.role, settings=self._settings
        )
        raw_refresh = security.generate_opaque_token()
        self._refresh_tokens.add(
            RefreshToken(
                user_id=user.id,
                family_id=family_id,
                token_hash=security.hash_token(raw_refresh),
                expires_at=clock.utcnow()
                + timedelta(days=self._settings.refresh_token_expire_days),
            )
        )
        return TokenPair(
            access_token=access_token, refresh_token=raw_refresh, expires_in=expires_in
        )

    def _create_one_time_token(self, user: User, purpose: TokenPurpose, lifetime: timedelta) -> str:
        raw = security.generate_opaque_token()
        self._one_time_tokens.add(
            OneTimeToken(
                user_id=user.id,
                purpose=purpose.value,
                token_hash=security.hash_token(raw),
                expires_at=clock.utcnow() + lifetime,
            )
        )
        return raw

    def _consume_one_time_token(self, raw: str, purpose: TokenPurpose) -> OneTimeToken:
        record = self._one_time_tokens.get_by_hash(security.hash_token(raw), purpose)
        now = clock.utcnow()
        if record is None or record.used_at is not None or record.expires_at <= now:
            raise InvalidTokenError("The link is invalid or has expired.")
        record.used_at = now
        return record

    def _verification_lifetime(self) -> timedelta:
        return timedelta(hours=self._settings.email_verification_expire_hours)

    def _send_verification_email(self, user: User, token: str) -> None:
        link = f"{self._settings.frontend_url}/verify-email?token={token}"
        self._mailer.send(
            to=user.email,
            subject="Verify your email address",
            body=f"Hi {user.name},\n\nConfirm your email address using the link below.\n\n{link}",
        )
