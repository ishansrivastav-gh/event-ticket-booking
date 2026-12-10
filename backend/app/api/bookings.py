from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import BookingOut, BookRequest
from app.services.booking_service import BookingService

router = APIRouter(tags=["bookings"])


def _service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(BookingRepository(db), EventRepository(db))


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book_tickets(
    event_id: int,
    payload: BookRequest,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(_service),
):
    return service.book(user.id, event_id, payload.tickets)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), service: BookingService = Depends(_service)):
    return service.list_for_user(user.id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(_service),
):
    return service.cancel(user.id, booking_id)
