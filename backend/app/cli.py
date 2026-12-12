import argparse
import getpass
import sys

from pydantic import TypeAdapter, ValidationError

from app.core import clock, security
from app.db.session import get_session_factory
from app.models import User
from app.models.enums import UserRole
from app.repositories.users import UserRepository
from app.schemas.auth import Password


def create_admin(name: str, email: str, password: str) -> None:
    try:
        TypeAdapter(Password).validate_python(password)
    except ValidationError as exc:
        sys.exit(exc.errors()[0]["msg"].removeprefix("Value error, "))

    with get_session_factory()() as session:
        users = UserRepository(session)
        if users.get_by_email(email) is not None:
            sys.exit(f"A user with email {email} already exists.")
        users.add(
            User(
                name=name,
                email=email.strip().lower(),
                password_hash=security.hash_password(password),
                role=UserRole.ADMIN.value,
                email_verified_at=clock.utcnow(),
            )
        )
        session.commit()
    print(f"Admin {email} created.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    subcommands = parser.add_subparsers(dest="command", required=True)
    admin = subcommands.add_parser("create-admin", help="Create a verified admin user")
    admin.add_argument("--name", required=True)
    admin.add_argument("--email", required=True)
    args = parser.parse_args()

    if args.command == "create-admin":
        create_admin(args.name, args.email, getpass.getpass("Password: "))


if __name__ == "__main__":
    main()
