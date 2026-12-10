from sqlalchemy import func, select

from app.models import Event, User
from app.seed import ADMIN_EMAIL, ADMIN_PASSWORD, DEMO_USER_EMAIL, seed
from tests.conftest import utcnow


def test_seed_creates_admin_demo_user_and_varied_events(db, client):
    seed(db)
    admin = db.scalar(select(User).where(User.email == ADMIN_EMAIL))
    assert admin and admin.role == "admin"
    assert db.scalar(select(User).where(User.email == DEMO_USER_EMAIL)).role == "user"

    events = db.scalars(select(Event)).all()
    assert len(events) >= 10
    assert {e.category for e in events} == {"concert", "conference", "sports", "theatre"}
    assert any(e.seats_available == 0 for e in events), "needs a sold-out event"
    assert any(e.starts_at < utcnow() for e in events), "needs a past event"

    login = client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert login.status_code == 200


def test_seed_is_idempotent(db):
    seed(db)
    first = db.scalar(select(func.count()).select_from(Event))
    seed(db)
    assert db.scalar(select(func.count()).select_from(Event)) == first
    assert db.scalar(select(func.count()).select_from(User)) == 2
