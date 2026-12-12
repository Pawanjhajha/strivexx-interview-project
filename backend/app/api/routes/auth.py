from fastapi import APIRouter, status
from fastapi.responses import Response

from app.api.deps import AuthServiceDep, ClientIpDep, CurrentUser
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenPair,
    VerifyEmailRequest,
)
from app.schemas.common import ERROR_RESPONSES, MessageResponse
from app.schemas.user import UserRead
from app.services.user_service import to_user_read

router = APIRouter(prefix="/auth", tags=["auth"], responses=ERROR_RESPONSES)


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, service: AuthServiceDep) -> UserRead:
    user = service.register(name=payload.name, email=payload.email, password=payload.password)
    return to_user_read(user)


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, service: AuthServiceDep, ip_address: ClientIpDep) -> TokenPair:
    return service.login(email=payload.email, password=payload.password, ip_address=ip_address)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, service: AuthServiceDep) -> TokenPair:
    return service.refresh(refresh_token=payload.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshRequest, service: AuthServiceDep) -> Response:
    service.logout(refresh_token=payload.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/verify-email", response_model=MessageResponse)
def verify_email(payload: VerifyEmailRequest, service: AuthServiceDep) -> MessageResponse:
    service.verify_email(token=payload.token)
    return MessageResponse(message="Email verified.")


@router.post(
    "/resend-verification", response_model=MessageResponse, status_code=status.HTTP_202_ACCEPTED
)
def resend_verification(user: CurrentUser, service: AuthServiceDep) -> MessageResponse:
    service.resend_verification(user)
    return MessageResponse(message="If your email is not yet verified, a new link has been sent.")


@router.post(
    "/forgot-password", response_model=MessageResponse, status_code=status.HTTP_202_ACCEPTED
)
def forgot_password(payload: ForgotPasswordRequest, service: AuthServiceDep) -> MessageResponse:
    service.forgot_password(email=payload.email)
    return MessageResponse(
        message="If an account exists for this email, a reset link has been sent."
    )


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest, service: AuthServiceDep) -> MessageResponse:
    service.reset_password(token=payload.token, new_password=payload.password)
    return MessageResponse(message="Password updated. Please sign in again.")
