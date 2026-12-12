import enum


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class TokenPurpose(str, enum.Enum):
    EMAIL_VERIFICATION = "email_verification"
    PASSWORD_RESET = "password_reset"
