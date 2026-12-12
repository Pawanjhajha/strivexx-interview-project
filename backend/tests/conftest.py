import os
import re
from collections.abc import Iterator
from dataclasses import dataclass, field

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-that-is-at-least-32-characters-long"
os.environ["FRONTEND_URL"] = "http://frontend.test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.api.deps import get_mailer  # noqa: E402
from app.core import clock, security  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402
from app.models.enums import UserRole  # noqa: E402

PASSWORD = "Sup3rSecret!"


@dataclass
class Outbox:
    messages: list[dict] = field(default_factory=list)

    def send(self, *, to: str, subject: str, body: str) -> None:
        self.messages.append({"to": to, "subject": subject, "body": body})

    def last_token(self) -> str:
        match = re.search(r"token=([\w-]+)", self.messages[-1]["body"])
        assert match, "no token link in the last email"
        return match.group(1)


@pytest.fixture
def session_factory() -> Iterator[sessionmaker[Session]]:
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        engine = create_engine(url)
    else:
        engine = create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
        )
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    with session_factory() as session:
        yield session


@pytest.fixture
def outbox() -> Outbox:
    return Outbox()


@pytest.fixture
def client(session_factory: sessionmaker[Session], outbox: Outbox) -> Iterator[TestClient]:
    def override_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_mailer] = lambda: outbox
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def register(client: TestClient):
    def _register(
        email: str = "jane@example.com", name: str = "Jane Doe", password: str = PASSWORD
    ):
        return client.post(
            "/api/v1/auth/register", json={"name": name, "email": email, "password": password}
        )

    return _register


@pytest.fixture
def login(client: TestClient):
    def _login(email: str = "jane@example.com", password: str = PASSWORD):
        return client.post("/api/v1/auth/login", json={"email": email, "password": password})

    return _login


@pytest.fixture
def tokens(register, login) -> dict:
    assert register().status_code == 201
    response = login()
    assert response.status_code == 200
    return response.json()


@pytest.fixture
def auth_header():
    def _header(access_token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {access_token}"}

    return _header


@pytest.fixture
def verified_tokens(client: TestClient, outbox: Outbox, tokens: dict) -> dict:
    response = client.post("/api/v1/auth/verify-email", json={"token": outbox.last_token()})
    assert response.status_code == 200
    return tokens


@pytest.fixture
def admin_tokens(db: Session, client: TestClient) -> dict:
    db.add(
        User(
            name="Admin",
            email="admin@example.com",
            password_hash=security.hash_password(PASSWORD),
            role=UserRole.ADMIN.value,
            email_verified_at=clock.utcnow(),
        )
    )
    db.commit()
    response = client.post(
        "/api/v1/auth/login", json={"email": "admin@example.com", "password": PASSWORD}
    )
    assert response.status_code == 200
    return response.json()


@pytest.fixture
def settings():
    from app.core.config import get_settings

    return get_settings()
