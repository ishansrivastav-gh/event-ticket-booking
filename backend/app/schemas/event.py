from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

Category = Literal["concert", "conference", "sports", "theatre"]
Price = Field(ge=0, max_digits=10, decimal_places=2)


def _as_utc(value: datetime) -> datetime:
    """Treat naive datetimes as UTC so comparisons are always timezone-aware."""
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


class EventCreate(BaseModel):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: Category
    starts_at: datetime
    ticket_price: Decimal = Price
    seats_available: StrictInt = Field(ge=0)

    _utc = field_validator("starts_at")(_as_utc)

    @field_validator("event_code", "name", "venue")
    @classmethod
    def _strip(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class EventUpdate(BaseModel):
    """Partial update: only the supplied fields change. Explicit nulls are rejected."""

    event_code: str = Field(default=None, min_length=1, max_length=50)
    name: str = Field(default=None, min_length=1, max_length=200)
    venue: str = Field(default=None, min_length=1, max_length=200)
    category: Category = None
    starts_at: datetime = None
    ticket_price: Decimal = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    seats_available: StrictInt = Field(default=None, ge=0)

    @field_validator("starts_at")
    @classmethod
    def _utc(cls, value: datetime) -> datetime:
        return _as_utc(value)

    @field_validator("event_code", "name", "venue")
    @classmethod
    def _strip(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(gt=0)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int


class EventPage(BaseModel):
    items: list[EventOut]
    total: int
    page: int
    limit: int
