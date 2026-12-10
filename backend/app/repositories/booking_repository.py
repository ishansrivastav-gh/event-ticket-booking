"""Database access for bookings (no business rules here)."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Booking


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, booking_id: int) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def add(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.flush()
        return booking

    def list_for_user(self, user_id: int) -> list[Booking]:
        rows = self.db.scalars(
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        ).all()
        return list(rows)

    def mark_cancelled(self, booking_id: int) -> bool:
        """Flip confirmed -> cancelled atomically; False if it was already cancelled."""
        result = self.db.execute(
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == "confirmed")
            .values(status="cancelled")
        )
        return result.rowcount == 1

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def refresh(self, booking: Booking) -> Booking:
        self.db.refresh(booking)
        return booking
