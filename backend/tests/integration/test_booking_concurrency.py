"""Race-condition tests: many simultaneous requests must never oversell or double-refund.

Each worker uses its own database session, exactly like separate HTTP requests would.
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app.core.errors import AppError
from app.models import Booking, Event
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.services.booking_service import BookingService
from tests.conftest import TestSession


def _service():
    session = TestSession()
    return BookingService(BookingRepository(session), EventRepository(session)), session


def _run_parallel(worker, count):
    barrier = Barrier(count)

    def wrapped(i):
        barrier.wait()  # release all threads at the same instant
        try:
            return worker(i)
        except AppError as exc:
            return exc.code

    with ThreadPoolExecutor(max_workers=count) as pool:
        return list(pool.map(wrapped, range(count)))


def test_twenty_buyers_race_for_five_seats(make_user, make_event, db):
    event = make_event(seats_available=5)
    users = [make_user() for _ in range(20)]

    def worker(i):
        service, session = _service()
        try:
            return service.book(users[i].id, event.id, 1)
        finally:
            session.close()

    results = _run_parallel(worker, 20)
    successes = [r for r in results if isinstance(r, Booking)]
    assert len(successes) == 5
    assert results.count("SOLD_OUT") + results.count("INVALID_TICKET_COUNT") == 15
    db.expire_all()
    assert db.get(Event, event.id).seats_available == 0


def test_multi_ticket_requests_never_oversell(make_user, make_event, db):
    event = make_event(seats_available=5)
    users = [make_user() for _ in range(10)]

    def worker(i):
        service, session = _service()
        try:
            return service.book(users[i].id, event.id, 2)
        finally:
            session.close()

    results = _run_parallel(worker, 10)
    sold = sum(r.tickets for r in results if isinstance(r, Booking))
    assert sold == 4  # two bookings of 2; the fifth seat cannot satisfy a request for 2
    db.expire_all()
    assert db.get(Event, event.id).seats_available == 1


def test_concurrent_cancellations_refund_seats_exactly_once(make_user, make_event, db):
    event = make_event(seats_available=10)
    user = make_user()
    service, session = _service()
    booking = service.book(user.id, event.id, 4)
    session.close()

    def worker(_):
        svc, sess = _service()
        try:
            return svc.cancel(user.id, booking.id)
        finally:
            sess.close()

    results = _run_parallel(worker, 10)
    assert sum(isinstance(r, Booking) for r in results) == 1
    assert results.count("ALREADY_CANCELLED") == 9
    db.expire_all()
    assert db.get(Event, event.id).seats_available == 10
