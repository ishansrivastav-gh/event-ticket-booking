from typing import Literal

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.core.database import get_db
from app.repositories.event_repository import EventRepository
from app.schemas.event import AddSeatsRequest, EventCreate, EventOut, EventPage, EventUpdate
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
