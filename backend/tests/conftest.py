"""Shared fixtures. Tests run against a REAL PostgreSQL database (never in-memory)."""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import create_app
import app.models  # noqa: F401  (register tables on Base.metadata)

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/ticketing_test",
)

test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


@pytest.fixture(scope="session", autouse=True)
def _schema():
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)


@pytest.fixture(autouse=True)
def _clean_tables():
    """Empty every table before each test so tests stay independent."""
    with test_engine.begin() as conn:
        conn.execute(text("TRUNCATE bookings, events, users RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def db():
    session = TestSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    app = create_app()

    def _override_get_db():
        session = TestSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db
    return TestClient(app)


# ---------------------------------------------------------------- factories
from datetime import datetime, timedelta, timezone  # noqa: E402
from decimal import Decimal  # noqa: E402

from app.core.security import create_access_token, hash_password  # noqa: E402
from app.models import Event, User  # noqa: E402


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


@pytest.fixture
def make_user(db):
    counter = {"n": 0}

    def _make(role: str = "user", email: str | None = None, name: str = "Test User") -> User:
        counter["n"] += 1
        user = User(
            name=name,
            email=email or f"user{counter['n']}@example.com",
            password_hash=hash_password("password123"),
            role=role,
        )
        db.add(user)
        db.commit()
        return user

    return _make


@pytest.fixture
def auth_headers():
    def _headers(user: User) -> dict:
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}

    return _headers


@pytest.fixture
def admin(make_user):
    return make_user(role="admin", email="admin@example.com", name="Admin")


@pytest.fixture
def member(make_user):
    return make_user(role="user", email="member@example.com", name="Member")


@pytest.fixture
def admin_headers(admin, auth_headers):
    return auth_headers(admin)


@pytest.fixture
def member_headers(member, auth_headers):
    return auth_headers(member)


@pytest.fixture
def make_event(db):
    counter = {"n": 0}

    def _make(**overrides) -> Event:
        counter["n"] += 1
        fields = dict(
            event_code=f"EVT-{counter['n']:03d}",
            name=f"Event {counter['n']}",
            venue="Main Hall",
            category="concert",
            starts_at=utcnow() + timedelta(days=7),
            ticket_price=Decimal("50.00"),
            seats_available=100,
        )
        fields.update(overrides)
        event = Event(**fields)
        db.add(event)
        db.commit()
        return event

    return _make
