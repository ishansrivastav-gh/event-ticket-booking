from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.core.database import get_db
from app.repositories.event_repository import EventFilters, EventRepository
from app.schemas.event import AddSeatsRequest, Category, EventCreate, EventOut, EventPage, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/events", tags=["events"], dependencies=[Depends(get_current_user)])


def _service(db: Session = Depends(get_db)) -> EventService:
    return EventService(EventRepository(db))


@router.post("", response_model=EventOut, status_code=201, dependencies=[Depends(require_admin)])
def create_event(payload: EventCreate, service: EventService = Depends(_service)):
    return service.create(payload)


@router.get("", response_model=EventPage)
def list_events(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    sort: Literal["date", "-date", "price", "-price"] = "date",
    service: EventService = Depends(_service),
):
    items, total = service.list_upcoming(page, limit, sort)
    return EventPage(items=items, total=total, page=page, limit=limit)


@router.get("/search", response_model=EventPage)
def search_events(
    q: str | None = Query(None, description="Name contains (case-insensitive)"),
    name: str | None = Query(None, description="Alias of q"),
    venue: str | None = None,
    category: Category | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: Decimal | None = Query(None, ge=0),
    max_price: Decimal | None = Query(None, ge=0),
    include_past: bool = False,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    sort: Literal["date", "-date", "price", "-price"] = "date",
    service: EventService = Depends(_service),
):
    def utc(value: datetime | None) -> datetime | None:
        return value.replace(tzinfo=timezone.utc) if value and value.tzinfo is None else value

    filters = EventFilters(
        name=name or q,
        venue=venue,
        category=category,
        date_from=utc(date_from),
        date_to=utc(date_to),
        min_price=min_price,
        max_price=max_price,
        include_past=include_past,
    )
    items, total = service.search(filters, page, limit, sort)
    return EventPage(items=items, total=total, page=page, limit=limit)


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, service: EventService = Depends(_service)):
    return service.get(event_id)


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)])
def update_event(event_id: int, payload: EventUpdate, service: EventService = Depends(_service)):
    return service.update(event_id, payload)


@router.delete("/{event_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_event(event_id: int, service: EventService = Depends(_service)):
    service.delete(event_id)
    return Response(status_code=204)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(require_admin)])
def add_seats(event_id: int, payload: AddSeatsRequest, service: EventService = Depends(_service)):
    return service.add_seats(event_id, payload.seats)
