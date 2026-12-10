"""Event business rules: unique codes, admin-managed lifecycle, seat top-ups."""
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from app.core.errors import AppError
from app.models import Event
from app.repositories.event_repository import EventFilters, EventRepository
from app.schemas.event import EventCreate, EventUpdate


def _not_found() -> AppError:
    return AppError(404, "NOT_FOUND", "Event not found")


def _code_taken() -> AppError:
    return AppError(409, "EVENT_CODE_EXISTS", "An event with this event code already exists")


class EventService:
    def __init__(self, events: EventRepository):
        self.events = events

    def create(self, data: EventCreate) -> Event:
        if self.events.get_by_code(data.event_code):
            raise _code_taken()
        try:
            return self.events.add(Event(**data.model_dump()))
        except IntegrityError:  # lost a race with a concurrent insert
            self.events.db.rollback()
            raise _code_taken()

    def get(self, event_id: int) -> Event:
        event = self.events.get(event_id)
        if event is None:
            raise _not_found()
        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)
        changes = data.model_dump(exclude_unset=True)
        new_code = changes.get("event_code")
        if new_code:
            clash = self.events.get_by_code(new_code)
            if clash and clash.id != event.id:
                raise _code_taken()
        for field, value in changes.items():
            setattr(event, field, value)
        try:
            return self.events.save(event)
        except IntegrityError:
            self.events.db.rollback()
            raise _code_taken()

    def delete(self, event_id: int) -> None:
        event = self.get(event_id)
        if self.events.has_confirmed_bookings(event.id):
            raise AppError(409, "EVENT_HAS_BOOKINGS", "Cannot delete an event that has confirmed bookings")
        self.events.delete(event)

    def add_seats(self, event_id: int, seats: int) -> Event:
        self.get(event_id)
        return self.events.add_seats(event_id, seats)

    def list_upcoming(self, page: int, limit: int, sort: str) -> tuple[list[Event], int]:
        # Listing is just an unfiltered search over upcoming events.
        return self.search(EventFilters(), page, limit, sort)

    def search(self, filters: EventFilters, page: int, limit: int, sort: str) -> tuple[list[Event], int]:
        if filters.min_price is not None and filters.max_price is not None and filters.min_price > filters.max_price:
            raise AppError(422, "VALIDATION_ERROR", "min_price cannot be greater than max_price")
        if filters.date_from and filters.date_to and filters.date_from > filters.date_to:
            raise AppError(422, "VALIDATION_ERROR", "date_from cannot be after date_to")
        return self.events.search(filters, datetime.now(timezone.utc), page, limit, sort)
