from datetime import timedelta

from tests.conftest import utcnow


def search(client, headers, **params):
    return client.get("/api/events/search", params=params, headers=headers)


def names(response):
    return sorted(e["name"] for e in response.json()["items"])


def test_requires_authentication(client):
    assert client.get("/api/events/search").status_code == 401


def test_no_filters_returns_all_upcoming(client, member_headers, make_event):
    make_event(name="A")
    make_event(name="B")
    response = search(client, member_headers)
    assert response.status_code == 200
    assert names(response) == ["A", "B"]


def test_filter_by_name_is_partial_and_case_insensitive(client, member_headers, make_event):
    make_event(name="Rock Night")
    make_event(name="Jazz Evening")
    assert names(search(client, member_headers, q="rock")) == ["Rock Night"]
    assert names(search(client, member_headers, name="EVENING")) == ["Jazz Evening"]


def test_filter_by_venue(client, member_headers, make_event):
    make_event(name="One", venue="City Arena")
    make_event(name="Two", venue="Riverside Hall")
    assert names(search(client, member_headers, venue="arena")) == ["One"]


def test_filter_by_category(client, member_headers, make_event):
    make_event(name="Gig", category="concert")
    make_event(name="Match", category="sports")
    assert names(search(client, member_headers, category="sports")) == ["Match"]


def test_filter_by_date_range_is_inclusive(client, member_headers, make_event):
    base = utcnow() + timedelta(days=10)
    make_event(name="Early", starts_at=base)
    make_event(name="Middle", starts_at=base + timedelta(days=5))
    make_event(name="Late", starts_at=base + timedelta(days=20))
    response = search(
        client,
        member_headers,
        date_from=(base + timedelta(days=1)).isoformat(),
        date_to=(base + timedelta(days=5)).isoformat(),
    )
    assert names(response) == ["Middle"]


def test_filter_by_price_range_is_inclusive(client, member_headers, make_event):
    make_event(name="Cheap", ticket_price=10)
    make_event(name="Mid", ticket_price=50)
    make_event(name="Pricey", ticket_price=200)
    assert names(search(client, member_headers, min_price=10, max_price=50)) == ["Cheap", "Mid"]
    assert names(search(client, member_headers, min_price=100)) == ["Pricey"]


def test_filters_combine_with_and(client, member_headers, make_event):
    make_event(name="Rock A", category="concert", ticket_price=20)
    make_event(name="Rock B", category="concert", ticket_price=90)
    make_event(name="Rock C", category="sports", ticket_price=20)
    response = search(client, member_headers, q="rock", category="concert", max_price=50)
    assert names(response) == ["Rock A"]


def test_past_events_excluded_unless_requested(client, member_headers, make_event):
    make_event(name="Gone", starts_at=utcnow() - timedelta(days=2))
    make_event(name="Soon")
    assert names(search(client, member_headers)) == ["Soon"]
    assert names(search(client, member_headers, include_past="true")) == ["Gone", "Soon"]


def test_wildcards_in_query_are_treated_literally(client, member_headers, make_event):
    make_event(name="100% Fun")
    make_event(name="Plain Show")
    assert names(search(client, member_headers, q="%")) == ["100% Fun"]
    assert names(search(client, member_headers, q="_")) == []


def test_no_matches_returns_empty_page(client, member_headers, make_event):
    make_event(name="Rock Night")
    body = search(client, member_headers, q="nothing-like-this").json()
    assert body["items"] == [] and body["total"] == 0


def test_pagination_and_sorting_apply_to_search(client, member_headers, make_event):
    for price in (30, 10, 20):
        make_event(ticket_price=price)
    body = search(client, member_headers, sort="price", limit=2, page=1).json()
    assert [e["ticket_price"] for e in body["items"]] == [10, 20]
    assert body["total"] == 3


def test_invalid_filters_are_rejected(client, member_headers):
    assert search(client, member_headers, category="party").status_code == 422
    assert search(client, member_headers, min_price=-1).status_code == 422
    assert search(client, member_headers, min_price=50, max_price=10).status_code == 422
    inverted = search(
        client,
        member_headers,
        date_from=(utcnow() + timedelta(days=5)).isoformat(),
        date_to=(utcnow() + timedelta(days=1)).isoformat(),
    )
    assert inverted.status_code == 422
    assert inverted.json()["error"]["code"] == "VALIDATION_ERROR"
