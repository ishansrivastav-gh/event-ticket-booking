"""Database access for events (no business rules here)."""
from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models import Event

_SORTS = {
    "date": (Event.starts_at.asc(), Event.id.asc()),
    "-date": (Event.starts_at.desc(), Event.id.asc()),
    "price": (Event.ticket_price.asc(), Event.id.asc()),
    "-price": (Event.ticket_price.desc(), Event.id.asc()),
}


class EventRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def get_by_code(self, code: str) -> Event | None:
        """Case-insensitive lookup so 'abc-1' and 'ABC-1' count as the same code."""
        return self.db.scalar(select(Event).where(func.lower(Event.event_code) == code.lower()))

    def add(self, event: Event) -> Event:
        self.db.add(event)
        self.db.commit()
        return event

    def save(self, event: Event) -> Event:
        self.db.commit()
        return event

    def delete(self, event: Event) -> None:
        self.db.delete(event)
        self.db.commit()

    def list_upcoming(self, now: datetime, page: int, limit: int, sort: str) -> tuple[list[Event], int]:
        condition = Event.starts_at > now
        total = self.db.scalar(select(func.count()).select_from(Event).where(condition)) or 0
        rows = self.db.scalars(
            select(Event)
            .where(condition)
            .order_by(*_SORTS[sort])
            .offset((page - 1) * limit)
            .limit(limit)
        ).all()
        return list(rows), total

    def add_seats(self, event_id: int, seats: int) -> Event | None:
        """Atomic increment performed in SQL (safe under concurrent bookings)."""
        self.db.execute(
            update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + seats)
        )
        self.db.commit()
        event = self.get(event_id)
        if event is not None:
            self.db.refresh(event)
        return event
