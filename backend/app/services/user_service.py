from app.core import clock
from app.models import User
from app.repositories.refresh_tokens import RefreshTokenRepository
from app.repositories.users import UserRepository
from app.schemas.user import DashboardRead, UserPage, UserRead


class UserService:
    def __init__(self, users: UserRepository, refresh_tokens: RefreshTokenRepository) -> None:
        self._users = users
        self._refresh_tokens = refresh_tokens

    def list_users(self, *, limit: int, offset: int) -> UserPage:
        items, total = self._users.list_page(limit=limit, offset=offset)
        return UserPage(
            items=[to_user_read(user) for user in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def dashboard(self, user: User) -> DashboardRead:
        return DashboardRead(
            active_sessions=self._refresh_tokens.count_active(user.id, clock.utcnow()),
            last_login_at=user.last_login_at,
        )


def to_user_read(user: User) -> UserRead:
    return UserRead(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        email_verified=user.is_email_verified,
        created_at=user.created_at,
    )
