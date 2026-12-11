# Test report

Generated from a real run (PostgreSQL 16, no in-memory database).

## Backend: pytest

```
101 passed
TOTAL coverage: 98% (667 statements, 16 missed)
```

| Area | Tests cover |
|---|---|
| Error format | AppError, 404 and 422 all share `{"error":{"code","message"}}` |
| Security | bcrypt hashing + salts, JWT round trip, expired and tampered tokens |
| Auth | register (hashed, no self-admin, duplicate email), login (no user enumeration), `/me` |
| Events | create/update/delete (admin only), unique code on create and update (case-insensitive), upcoming-only list, pagination, sorting, add-seats validation |
| Search | name, venue, category, date range, price range, combined filters, `%`/`_` treated literally, validation |
| Bookings | ticket count rules (0, -1, 2.5, "abc", null, true, over capacity), seats unchanged on rejection, past events, sold out, price frozen at booking time, own bookings only |
| Cancellation | owner only, admin cannot cancel others', before start only, seats returned once, no double cancel |
| Concurrency | 20 buyers for 5 seats sells exactly 5; multi-ticket races never oversell; 10 simultaneous cancels refund exactly once |
| Hardening | login rate limit, CORS allow-list, security headers |
| Seed | admin, demo user, 12 varied events, idempotent |

Run: `cd backend && pytest --cov=app --cov-report=term-missing`

## Frontend: Vitest + React Testing Library

```
8 test files, 43 tests passed
Statement coverage: 56.9% overall (logic and components are high; Admin, Auth and Navbar pages have no tests yet)
```

Covers: status rules (sold out / started / cancellable), API client (token, 204, error shape, network failure), ticket card (disabled states, low-stock warning), booking modal (quantity bounds, live total, server error), booking card (Cancel only when allowed), route guards, and the dashboard and My Bookings page flows.

Run: `cd frontend && npm test` (coverage: `npm run test:coverage`)
