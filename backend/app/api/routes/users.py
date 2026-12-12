from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import AdminUser, CurrentUser, UserServiceDep, VerifiedUser
from app.schemas.common import ERROR_RESPONSES
from app.schemas.user import DashboardRead, UserPage, UserRead
from app.services.user_service import to_user_read

router = APIRouter(tags=["users"], responses=ERROR_RESPONSES)


@router.get("/users/me", response_model=UserRead)
def read_current_user(user: CurrentUser) -> UserRead:
    return to_user_read(user)


@router.get("/users", response_model=UserPage)
def list_users(
    _: AdminUser,
    service: UserServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> UserPage:
    return service.list_users(limit=limit, offset=offset)


@router.get("/dashboard", response_model=DashboardRead)
def read_dashboard(user: VerifiedUser, service: UserServiceDep) -> DashboardRead:
    return service.dashboard(user)
