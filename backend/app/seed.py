"""Demo data so reviewers can explore the app immediately. Safe to run repeatedly."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Event, User

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "Admin@12345"
DEMO_USER_EMAIL = "user@example.com"
DEMO_USER_PASSWORD = "User@12345"

# (code, name, venue, category, days from now, price, seats)
_EVENTS = [
    ("CONC-001", "Indie Rock Night", "City Arena", "concert", 5, "45.00", 250),
    ("CONC-002", "Classical Evenings: Beethoven", "Grand Concert Hall", "concert", 12, "80.00", 120),
    ("CONC-003", "Electronic Dreams Festival", "Riverside Park", "concert", 30, "120.00", 3),
    ("CONF-001", "DevSummit 2027", "Tech Convention Centre", "conference", 20, "199.00", 400),
    ("CONF-002", "AI in Healthcare Forum", "Medical Institute Auditorium", "conference", 8, "150.00", 80),
    ("SPRT-001", "City Derby: United vs Rovers", "National Stadium", "sports", 3, "35.00", 5000),
    ("SPRT-002", "Marathon Charity Run", "Harbour Front", "sports", 45, "15.00", 1000),
    ("SPRT-003", "Cricket Finals", "Eden Ground", "sports", 15, "60.00", 0),  # sold out
    ("THTR-001", "Hamlet", "Royal Theatre", "theatre", 10, "55.00", 150),
    ("THTR-002", "The Phantom Returns", "Opera House", "theatre", 25, "95.00", 200),
    ("THTR-003", "Stand-up Comedy Showcase", "Laugh Factory", "theatre", 2, "25.00", 60),
    ("CONC-004", "Jazz Under the Stars (past)", "Rooftop Garden", "concert", -7, "30.00", 40),
]


def seed(db: Session) -> None:
    _ensure_user(db, "Admin", ADMIN_EMAIL, ADMIN_PASSWORD, "admin")
    _ensure_user(db, "Demo User", DEMO_USER_EMAIL, DEMO_USER_PASSWORD, "user")
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    for code, name, venue, category, days, price, seats in _EVENTS:
        if db.scalar(select(Event).where(Event.event_code == code)):
            continue
        db.add(
            Event(
                event_code=code,
                name=name,
                venue=venue,
                category=category,
                starts_at=now + timedelta(days=days),
                ticket_price=Decimal(price),
                seats_available=seats,
            )
        )
    db.commit()


def _ensure_user(db: Session, name: str, email: str, password: str, role: str) -> None:
    if db.scalar(select(User).where(User.email == email)):
        return
    db.add(User(name=name, email=email, password_hash=hash_password(password), role=role))
    db.commit()
