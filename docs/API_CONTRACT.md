# API Contract

All endpoints are under `/api`. Errors share one shape:
`{"error": {"code": "SOLD_OUT", "message": "..."}}`

## Auth
| Method | Path | Body | Success |
|---|---|---|---|
| POST | /api/auth/register | `{name,email,password}` | 201 `{user}` |
| POST | /api/auth/login | `{email,password}` | 200 `{access_token, token_type, user}`; 429 `RATE_LIMITED` after 10 attempts/min per IP |
| GET | /api/auth/me | (JWT) | 200 `{user}` |

## Events (JWT required)
| Method | Path | Notes |
|---|---|---|
| POST | /api/events | admin, 201 |
| GET | /api/events | upcoming only; `page,limit,sort(date,-date,price,-price)`; returns `{items,total,page,limit}` |
| GET | /api/events/{id} | single event |
| GET | /api/events/search | `q` (alias `name`), `venue,category,date_from,date_to,min_price,max_price,include_past,page,limit,sort`; same paged shape |
| PUT | /api/events/{id} | admin, partial update (only supplied fields change) |
| DELETE | /api/events/{id} | admin, 204; 409 `EVENT_HAS_BOOKINGS` if confirmed bookings exist |
| POST | /api/events/{id}/add-seats | admin, `{seats}` |

## Bookings (JWT required)
| Method | Path | Notes |
|---|---|---|
| POST | /api/events/{id}/book | `{tickets}`, 201 |
| GET | /api/bookings/me | own bookings |
| POST | /api/bookings/{id}/cancel | owner only, before event start |

## Models
- **Event**: id, event_code (unique), name, venue, category (concert|conference|sports|theatre), starts_at (ISO 8601), ticket_price, seats_available
- **Booking**: id, user_id, event_id, tickets, total_price, booked_at, status (confirmed|cancelled)

## Error codes
VALIDATION_ERROR 422, UNAUTHORIZED 401, FORBIDDEN 403, NOT_FOUND 404,
EVENT_CODE_EXISTS 409, EMAIL_EXISTS 409, SOLD_OUT 409, INVALID_TICKET_COUNT 400,
EVENT_ALREADY_STARTED 400, ALREADY_CANCELLED 409, CANCELLATION_CLOSED 400,
EVENT_HAS_BOOKINGS 409, RATE_LIMITED 429

`SOLD_OUT` is returned when no seats remain; `INVALID_TICKET_COUNT` when tickets is not a whole number >= 1 or exceeds the seats left.
