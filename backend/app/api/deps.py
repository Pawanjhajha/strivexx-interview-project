from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.errors import AuthenticationError, EmailNotVerifiedError, PermissionDeniedError
from app.db.session import get_db
from app.models import User
from app.repositories.login_attempts import LoginAttemptRepository
from app.repositories.one_time_tokens import OneTimeTokenRepository
from app.repositories.refresh_tokens import RefreshTokenRepository
from app.repositories.users import UserRepository
from app.services.auth_service import AuthService
from app.services.login_throttle import LoginThrottle
from app.services.mailer import ConsoleMailer, Mailer
from app.services.user_service import UserService

bearer_scheme = HTTPBearer(auto_error=False)

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[Session, Depends(get_db)]


def get_mailer() -> Mailer:
    return ConsoleMailer()


def get_auth_service(
    session: SessionDep, settings: SettingsDep, mailer: Annotated[Mailer, Depends(get_mailer)]
) -> AuthService:
    return AuthService(
        session=session,
        users=UserRepository(session),
        refresh_tokens=RefreshTokenRepository(session),
        one_time_tokens=OneTimeTokenRepository(session),
        throttle=LoginThrottle(LoginAttemptRepository(session), settings),
        mailer=mailer,
        settings=settings,
    )


def get_user_service(session: SessionDep) -> UserService:
    return UserService(UserRepository(session), RefreshTokenRepository(session))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_client_ip(request: Request, settings: SettingsDep) -> str:
    if settings.trust_forwarded_for:
        forwarded = request.headers.get("x-forwarded-for", "")
        candidates = [part.strip() for part in forwarded.split(",") if part.strip()]
        if candidates:
            return candidates[-1]
    return request.client.host if request.client else "unknown"


ClientIpDep = Annotated[str, Depends(get_client_ip)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_service: AuthServiceDep,
) -> User:
    if credentials is None:
        raise AuthenticationError()
    return auth_service.authenticate(credentials.credentials)


def require_verified_user(user: Annotated[User, Depends(get_current_user)]) -> User:
    if not user.is_email_verified:
        raise EmailNotVerifiedError()
    return user


def require_admin(user: Annotated[User, Depends(require_verified_user)]) -> User:
    if not user.is_admin:
        raise PermissionDeniedError()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
VerifiedUser = Annotated[User, Depends(require_verified_user)]
AdminUser = Annotated[User, Depends(require_admin)]
