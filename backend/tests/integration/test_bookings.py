from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.models import Booking, Event
from tests.conftest import utcnow


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats_of(db, event_id) -> int:
    db.expire_all()
    return db.get(Event, event_id).seats_available


def booking_count(db) -> int:
    db.expire_all()
    return db.scalar(select(func.count()).select_from(Booking))


class TestBookTickets:
    def test_successful_booking_stores_record_and_reduces_seats(self, client, db, member, member_headers, make_event):
        event = make_event(ticket_price=Decimal("49.99"), seats_available=10)
        response = book(client, member_headers, event.id, 3)
        assert response.status_code == 201
        body = response.json()
        assert body["user_id"] == member.id and body["event_id"] == event.id
        assert body["tickets"] == 3
        assert body["total_price"] == pytest.approx(149.97)
        assert body["status"] == "confirmed"
        assert body["booked_at"]
        assert body["event"]["name"] == event.name
        assert seats_of(db, event.id) == 7

    def test_requires_authentication(self, client, make_event):
        event = make_event()
        assert client.post(f"/api/events/{event.id}/book", json={"tickets": 1}).status_code == 401

    def test_unknown_event_is_404(self, client, member_headers):
        assert book(client, member_headers, 999, 1).status_code == 404

    @pytest.mark.parametrize("bad", [0, -1, 2.5, "abc", "2", None, True, [1], {"n": 1}])
    def test_invalid_ticket_count_is_rejected_and_seats_unchanged(self, client, db, member_headers, make_event, bad):
        event = make_event(seats_available=10)
        response = book(client, member_headers, event.id, bad)
        assert response.status_code == 400, bad
        assert response.json()["error"]["code"] == "INVALID_TICKET_COUNT"
        assert seats_of(db, event.id) == 10
        assert booking_count(db) == 0

    def test_missing_tickets_field_is_rejected(self, client, member_headers, make_event):
        event = make_event()
        response = client.post(f"/api/events/{event.id}/book", json={}, headers=member_headers)
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "INVALID_TICKET_COUNT"

    def test_cannot_book_more_than_seats_available(self, client, db, member_headers, make_event):
        event = make_event(seats_available=4)
        response = book(client, member_headers, event.id, 5)
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "INVALID_TICKET_COUNT"
        assert seats_of(db, event.id) == 4
        assert booking_count(db) == 0

    def test_can_book_exactly_the_remaining_seats_then_event_is_sold_out(self, client, db, member_headers, make_event):
        event = make_event(seats_available=4)
        assert book(client, member_headers, event.id, 4).status_code == 201
        assert seats_of(db, event.id) == 0
        again = book(client, member_headers, event.id, 1)
        assert again.status_code == 409
        assert again.json()["error"]["code"] == "SOLD_OUT"

    def test_past_event_cannot_be_booked(self, client, db, member_headers, make_event):
        event = make_event(starts_at=utcnow() - timedelta(minutes=1), seats_available=10)
        response = book(client, member_headers, event.id, 1)
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "EVENT_ALREADY_STARTED"
        assert seats_of(db, event.id) == 10
        assert booking_count(db) == 0

    def test_total_price_uses_price_at_booking_time(self, client, member_headers, admin_headers, make_event):
        event = make_event(ticket_price=Decimal("20.00"))
        book(client, member_headers, event.id, 2)
        client.put(f"/api/events/{event.id}", json={"ticket_price": 99}, headers=admin_headers)
        mine = client.get("/api/bookings/me", headers=member_headers).json()
        assert mine[0]["total_price"] == 40.0


class TestMyBookings:
    def test_requires_authentication(self, client):
        assert client.get("/api/bookings/me").status_code == 401

    def test_lists_only_own_bookings_newest_first(self, client, member_headers, make_user, auth_headers, make_event):
        first, second = make_event(), make_event()
        other_headers = auth_headers(make_user())
        book(client, member_headers, first.id, 1)
        book(client, member_headers, second.id, 2)
        book(client, other_headers, first.id, 1)
        mine = client.get("/api/bookings/me", headers=member_headers).json()
        assert [b["event_id"] for b in mine] == [second.id, first.id]
        assert len(client.get("/api/bookings/me", headers=other_headers).json()) == 1

    def test_empty_list_when_no_bookings(self, client, member_headers):
        assert client.get("/api/bookings/me", headers=member_headers).json() == []


class TestCancelBooking:
    def make_booking(self, client, headers, event, tickets=2):
        return book(client, headers, event.id, tickets).json()

    def cancel(self, client, headers, booking_id):
        return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)

    def test_owner_can_cancel_and_seats_are_returned(self, client, db, member_headers, make_event):
        event = make_event(seats_available=10)
        booking = self.make_booking(client, member_headers, event, 3)
        assert seats_of(db, event.id) == 7
        response = self.cancel(client, member_headers, booking["id"])
        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"
        assert seats_of(db, event.id) == 10

    def test_requires_authentication(self, client):
        assert client.post("/api/bookings/1/cancel").status_code == 401

    def test_other_users_cannot_cancel(self, client, db, member_headers, make_user, auth_headers, make_event):
        event = make_event(seats_available=10)
        booking = self.make_booking(client, member_headers, event, 2)
        stranger = auth_headers(make_user())
        response = self.cancel(client, stranger, booking["id"])
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "FORBIDDEN"
        assert seats_of(db, event.id) == 8

    def test_admin_cannot_cancel_someone_elses_booking(self, client, member_headers, admin_headers, make_event):
        booking = self.make_booking(client, member_headers, make_event())
        assert self.cancel(client, admin_headers, booking["id"]).status_code == 403

    def test_cannot_cancel_twice_and_seats_not_returned_twice(self, client, db, member_headers, make_event):
        event = make_event(seats_available=10)
        booking = self.make_booking(client, member_headers, event, 2)
        self.cancel(client, member_headers, booking["id"])
        second = self.cancel(client, member_headers, booking["id"])
        assert second.status_code == 409
        assert second.json()["error"]["code"] == "ALREADY_CANCELLED"
        assert seats_of(db, event.id) == 10

    def test_cannot_cancel_after_event_has_started(self, client, db, member_headers, member, make_event):
        event = make_event(seats_available=10)
        booking = self.make_booking(client, member_headers, event, 2)
        # The event starts after the booking was made.
        event.starts_at = utcnow() - timedelta(minutes=5)
        db.commit()
        response = self.cancel(client, member_headers, booking["id"])
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "CANCELLATION_CLOSED"
        assert db.get(Booking, booking["id"]).status == "confirmed"
        assert seats_of(db, event.id) == 8

    def test_unknown_booking_is_404(self, client, member_headers):
        assert self.cancel(client, member_headers, 999).status_code == 404

    def test_cancelled_booking_still_listed_with_status(self, client, member_headers, make_event):
        booking = self.make_booking(client, member_headers, make_event())
        self.cancel(client, member_headers, booking["id"])
        mine = client.get("/api/bookings/me", headers=member_headers).json()
        assert mine[0]["status"] == "cancelled"


class TestDeleteEventWithBookings:
    def test_event_with_confirmed_bookings_cannot_be_deleted(self, client, admin_headers, member_headers, make_event):
        event = make_event()
        book(client, member_headers, event.id, 1)
        response = client.delete(f"/api/events/{event.id}", headers=admin_headers)
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "EVENT_HAS_BOOKINGS"

    def test_event_with_only_cancelled_bookings_can_be_deleted(self, client, admin_headers, member_headers, make_event):
        event = make_event()
        booking = book(client, member_headers, event.id, 1).json()
        client.post(f"/api/bookings/{booking['id']}/cancel", headers=member_headers)
        assert client.delete(f"/api/events/{event.id}", headers=admin_headers).status_code == 204
