import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.enums import UserRole


class UserRead(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    role: UserRole
    email_verified: bool
    created_at: datetime


class UserPage(BaseModel):
    items: list[UserRead]
    total: int
    limit: int
    offset: int


class DashboardRead(BaseModel):
    active_sessions: int
    last_login_at: datetime | None
