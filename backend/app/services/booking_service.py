"""Booking and cancellation business rules.

Seat accounting is done with guarded SQL UPDATEs so concurrent requests can neither
oversell an event nor refund the same booking twice.
"""
from datetime import datetime, timezone
from decimal import Decimal

from app.core.errors import AppError
from app.models import Booking
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository

CENT = Decimal("0.01")


def _validate_ticket_count(tickets: object) -> int:
    """Tickets must be a whole number >= 1. bool is an int subclass, so reject it explicitly."""
    if isinstance(tickets, bool) or not isinstance(tickets, int) or tickets < 1:
        raise AppError(400, "INVALID_TICKET_COUNT", "Tickets must be a whole number of at least 1")
    return tickets


class BookingService:
    def __init__(self, bookings: BookingRepository, events: EventRepository):
        self.bookings = bookings
        self.events = events

    def book(self, user_id: int, event_id: int, tickets: object) -> Booking:
        count = _validate_ticket_count(tickets)
        if self.events.get(event_id) is None:
            raise AppError(404, "NOT_FOUND", "Event not found")

        now = datetime.now(timezone.utc)
        try:
            price = self.events.reserve_seats(event_id, count, now)
            if price is None:
                raise self._explain_failed_reservation(event_id, count, now)
            booking = Booking(
                user_id=user_id,
                event_id=event_id,
                tickets=count,
                total_price=(price * count).quantize(CENT),  # price frozen at booking time
                booked_at=now,
                status="confirmed",
            )
            self.bookings.add(booking)
            self.bookings.commit()  # seats + booking succeed or fail together
        except Exception:
            self.bookings.rollback()
            raise
        return self.bookings.refresh(booking)

    def list_for_user(self, user_id: int) -> list[Booking]:
        return self.bookings.list_for_user(user_id)

    def cancel(self, user_id: int, booking_id: int) -> Booking:
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise AppError(404, "NOT_FOUND", "Booking not found")
        if booking.user_id != user_id:
            raise AppError(403, "FORBIDDEN", "You can only cancel your own bookings")
        if booking.status == "cancelled":
            raise AppError(409, "ALREADY_CANCELLED", "This booking is already cancelled")

        event = self.events.get_fresh(booking.event_id)
        if event.starts_at <= datetime.now(timezone.utc):
            raise AppError(400, "CANCELLATION_CLOSED", "The event has already started")

        try:
            if not self.bookings.mark_cancelled(booking.id):
                raise AppError(409, "ALREADY_CANCELLED", "This booking is already cancelled")
            self.events.release_seats(booking.event_id, booking.tickets)
            self.bookings.commit()
        except Exception:
            self.bookings.rollback()
            raise
        return self.bookings.refresh(booking)

    def _explain_failed_reservation(self, event_id: int, count: int, now: datetime) -> AppError:
        """Work out why the guarded UPDATE matched nothing, to give a precise error."""
        event = self.events.get_fresh(event_id)
        if event is None:
            return AppError(404, "NOT_FOUND", "Event not found")
        if event.starts_at <= now:
            return AppError(400, "EVENT_ALREADY_STARTED", "This event has already started")
        if event.seats_available == 0:
            return AppError(409, "SOLD_OUT", "This event is sold out")
        return AppError(
            400,
            "INVALID_TICKET_COUNT",
            f"Only {event.seats_available} ticket(s) left; you asked for {count}",
        )
