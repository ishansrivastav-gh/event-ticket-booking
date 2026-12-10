from datetime import timedelta

from tests.conftest import utcnow


def payload(**overrides):
    body = {
        "event_code": "CONC-001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": (utcnow() + timedelta(days=10)).isoformat(),
        "ticket_price": 49.5,
        "seats_available": 200,
    }
    body.update(overrides)
    return body


class TestCreateEvent:
    def test_admin_can_create(self, client, admin_headers):
        response = client.post("/api/events", json=payload(), headers=admin_headers)
        assert response.status_code == 201
        body = response.json()
        assert body["id"] and body["event_code"] == "CONC-001"
        assert body["ticket_price"] == 49.5 and body["seats_available"] == 200

    def test_requires_authentication(self, client):
        assert client.post("/api/events", json=payload()).status_code == 401

    def test_regular_user_is_forbidden(self, client, member_headers):
        response = client.post("/api/events", json=payload(), headers=member_headers)
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "FORBIDDEN"

    def test_duplicate_event_code_is_rejected(self, client, admin_headers):
        client.post("/api/events", json=payload(), headers=admin_headers)
        response = client.post("/api/events", json=payload(name="Other"), headers=admin_headers)
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "EVENT_CODE_EXISTS"

    def test_duplicate_code_check_ignores_case(self, client, admin_headers):
        client.post("/api/events", json=payload(event_code="abc-1"), headers=admin_headers)
        response = client.post("/api/events", json=payload(event_code="ABC-1"), headers=admin_headers)
        assert response.status_code == 409

    def test_invalid_payloads_are_rejected(self, client, admin_headers):
        for bad in (
            payload(ticket_price=-1),
            payload(seats_available=-5),
            payload(category="party"),
            payload(name=""),
            payload(starts_at="not-a-date"),
        ):
            response = client.post("/api/events", json=bad, headers=admin_headers)
            assert response.status_code == 422, bad
            assert response.json()["error"]["code"] == "VALIDATION_ERROR"

    def test_missing_field_is_rejected(self, client, admin_headers):
        body = payload()
        del body["venue"]
        assert client.post("/api/events", json=body, headers=admin_headers).status_code == 422


class TestListEvents:
    def test_requires_authentication(self, client):
        assert client.get("/api/events").status_code == 401

    def test_returns_only_upcoming_events_sorted_by_date(self, client, member_headers, make_event):
        soon = make_event(name="Soon", starts_at=utcnow() + timedelta(days=1))
        later = make_event(name="Later", starts_at=utcnow() + timedelta(days=9))
        make_event(name="Past", starts_at=utcnow() - timedelta(days=1))
        response = client.get("/api/events", headers=member_headers)
        assert response.status_code == 200
        body = response.json()
        assert [e["id"] for e in body["items"]] == [soon.id, later.id]
        assert body["total"] == 2

    def test_pagination(self, client, member_headers, make_event):
        for i in range(5):
            make_event(starts_at=utcnow() + timedelta(days=i + 1))
        page2 = client.get("/api/events?page=2&limit=2", headers=member_headers).json()
        assert len(page2["items"]) == 2
        assert page2["page"] == 2 and page2["limit"] == 2 and page2["total"] == 5

    def test_sort_by_price_descending(self, client, member_headers, make_event):
        make_event(ticket_price=10)
        make_event(ticket_price=90)
        make_event(ticket_price=40)
        body = client.get("/api/events?sort=-price", headers=member_headers).json()
        assert [e["ticket_price"] for e in body["items"]] == [90, 40, 10]

    def test_invalid_limit_is_rejected(self, client, member_headers):
        assert client.get("/api/events?limit=0", headers=member_headers).status_code == 422
        assert client.get("/api/events?limit=1000", headers=member_headers).status_code == 422


class TestGetEvent:
    def test_returns_event(self, client, member_headers, make_event):
        event = make_event()
        response = client.get(f"/api/events/{event.id}", headers=member_headers)
        assert response.status_code == 200 and response.json()["id"] == event.id

    def test_unknown_event_is_404(self, client, member_headers):
        response = client.get("/api/events/999", headers=member_headers)
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "NOT_FOUND"


class TestUpdateEvent:
    def test_admin_can_update_fields(self, client, admin_headers, make_event):
        event = make_event()
        response = client.put(
            f"/api/events/{event.id}",
            json={"name": "Renamed", "ticket_price": 75},
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Renamed"
        assert response.json()["ticket_price"] == 75
        assert response.json()["venue"] == event.venue  # untouched

    def test_keeping_own_code_is_allowed(self, client, admin_headers, make_event):
        event = make_event(event_code="KEEP-1")
        response = client.put(
            f"/api/events/{event.id}", json={"event_code": "KEEP-1", "name": "X"}, headers=admin_headers
        )
        assert response.status_code == 200

    def test_changing_to_an_existing_code_is_rejected(self, client, admin_headers, make_event):
        make_event(event_code="TAKEN-1")
        other = make_event(event_code="FREE-1")
        response = client.put(
            f"/api/events/{other.id}", json={"event_code": "TAKEN-1"}, headers=admin_headers
        )
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "EVENT_CODE_EXISTS"

    def test_regular_user_is_forbidden(self, client, member_headers, make_event):
        event = make_event()
        assert client.put(f"/api/events/{event.id}", json={"name": "x"}, headers=member_headers).status_code == 403

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.put("/api/events/999", json={"name": "x"}, headers=admin_headers).status_code == 404

    def test_invalid_update_is_rejected(self, client, admin_headers, make_event):
        event = make_event()
        response = client.put(f"/api/events/{event.id}", json={"ticket_price": -3}, headers=admin_headers)
        assert response.status_code == 422


class TestDeleteEvent:
    def test_admin_can_delete(self, client, admin_headers, member_headers, make_event):
        event = make_event()
        assert client.delete(f"/api/events/{event.id}", headers=admin_headers).status_code == 204
        assert client.get(f"/api/events/{event.id}", headers=member_headers).status_code == 404

    def test_regular_user_is_forbidden(self, client, member_headers, make_event):
        event = make_event()
        assert client.delete(f"/api/events/{event.id}", headers=member_headers).status_code == 403

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.delete("/api/events/999", headers=admin_headers).status_code == 404


class TestAddSeats:
    def test_admin_adds_seats(self, client, admin_headers, make_event):
        event = make_event(seats_available=10)
        response = client.post(f"/api/events/{event.id}/add-seats", json={"seats": 50}, headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["seats_available"] == 60

    def test_regular_user_is_forbidden(self, client, member_headers, make_event):
        event = make_event()
        response = client.post(f"/api/events/{event.id}/add-seats", json={"seats": 5}, headers=member_headers)
        assert response.status_code == 403

    def test_rejects_non_positive_or_non_integer_seats(self, client, admin_headers, make_event):
        event = make_event(seats_available=10)
        for bad in (0, -5, 2.5, "ten", None):
            response = client.post(
                f"/api/events/{event.id}/add-seats", json={"seats": bad}, headers=admin_headers
            )
            assert response.status_code == 422, bad
        again = client.get(f"/api/events/{event.id}", headers=admin_headers).json()
        assert again["seats_available"] == 10

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.post("/api/events/999/add-seats", json={"seats": 5}, headers=admin_headers).status_code == 404
