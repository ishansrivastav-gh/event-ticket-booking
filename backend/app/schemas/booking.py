from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class BookRequest(BaseModel):
    # Deliberately untyped: the service validates it so every bad value yields the
    # same clear INVALID_TICKET_COUNT error instead of a generic 422.
    tickets: Any = None


class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventSummary
