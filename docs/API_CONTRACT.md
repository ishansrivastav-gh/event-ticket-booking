# API Contract

All endpoints are under `/api`. Errors share one shape:
`{"error": {"code": "SOLD_OUT", "message": "..."}}`

## Auth
| Method | Path | Body | Success |
|---|---|---|---|
| POST | /api/auth/register | `{name,email,password}` | 201 `{user}` |
| POST | /api/auth/login | `{email,password}` | 200 `{access_token, token_type, user}` |

## Events (JWT required)
| Method | Path | Notes |
|---|---|---|
| POST | /api/events | admin, 201 |
| GET | /api/events | upcoming only; `page,limit,sort` |
| GET | /api/events/search | `q,venue,category,date_from,date_to,min_price,max_price,page,limit` |
| PUT | /api/events/{id} | admin |
| DELETE | /api/events/{id} | admin, 204 |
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
EVENT_ALREADY_STARTED 400, ALREADY_CANCELLED 409, CANCELLATION_CLOSED 400
