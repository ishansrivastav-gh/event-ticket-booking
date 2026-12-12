# Boxoffice: Event Ticket Booking System

[![CI](https://github.com/ishansrivastav-gh/event-ticket-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/ishansrivastav-gh/event-ticket-booking/actions/workflows/ci.yml)

A full-stack event ticketing app built test-first. Browse upcoming events, search and filter, book tickets, and cancel bookings. Admins manage events and seats.

- **Backend:** FastAPI, SQLAlchemy, Alembic, PostgreSQL, JWT (PyJWT) + bcrypt
- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS v4 (HTML5/CSS3)
- **Tests:** pytest (101 tests, 98% coverage) and Vitest + React Testing Library (43 tests)
- **Extras:** race-safe booking, Swagger docs, seed data, Docker Compose, GitHub Actions CI

## Features

**Users:** register and log in; view upcoming events; search by name, venue, category, date range and price range; sort and paginate; book N tickets with a live total; see "My Bookings" and cancel eligible ones.

**Admins:** add, edit and delete events; add seats.

**Business rules (all enforced server-side and tested):**

| Rule | Behaviour |
|---|---|
| Unique event code | Duplicates rejected on create and update (case-insensitive), `409 EVENT_CODE_EXISTS` |
| Ticket count | Whole number â‰¥ 1 and â‰¤ seats left, else `400 INVALID_TICKET_COUNT` and seats are unchanged |
| Sold out / past | `409 SOLD_OUT`; started events return `400 EVENT_ALREADY_STARTED` |
| Booking record | user, event, tickets, total (price at booking time Ã— tickets), timestamp, status |
| Cancellation | Owner only, before the event starts, seats returned, never twice |

## Architecture

```
React SPA â”€â”€HTTP/JSONâ”€â”€> FastAPI routers â”€â”€> services (business rules) â”€â”€> repositories â”€â”€> PostgreSQL
                          (HTTP only)         BookingService, EventService,   (SQLAlchemy)
                                              AuthService
```

- **Routers** only translate HTTP. **Services** hold every rule. **Repositories** hold every query (single responsibility; services depend on repositories, not on SQL).
- **No overselling:** seats are taken with one guarded statement, `UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n AND starts_at > :now`. Cancellation flips status with `WHERE status = 'confirmed'`, so a booking can only be refunded once. Concurrency tests prove both.
- **One error shape** everywhere: `{"error": {"code": "SOLD_OUT", "message": "..."}}`.
- Full endpoint list: [`docs/API_CONTRACT.md`](docs/API_CONTRACT.md). Live Swagger UI at `/docs` when the API runs.

## Run it locally

### Option A: Docker (one command)

```bash
git clone https://github.com/ishansrivastav-gh/event-ticket-booking.git
cd event-ticket-booking
docker compose up --build
docker compose exec backend python -m scripts.seed
```

App: http://localhost:5173 Â· API: http://localhost:8000 Â· Swagger: http://localhost:8000/docs

### Option B: manually

Requirements: Python 3.12, Node 22, PostgreSQL 16.

```bash
git clone https://github.com/ishansrivastav-gh/event-ticket-booking.git
cd event-ticket-booking

# database
createdb ticketing && createdb ticketing_test      # or use docker: docker compose up db

# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp ../.env.example .env                             # adjust DATABASE_URL if needed
alembic upgrade head
python -m scripts.seed
uvicorn app.main:app --reload                       # http://localhost:8000

# frontend (new terminal)
cd frontend
npm install
npm run dev                                         # http://localhost:5173
```

### Demo accounts (created by the seed script)

| Role | Email | Password |
|---|---|---|
| Admin | admin@example.com | Admin@12345 |
| User | user@example.com | User@12345 |

Self-registration always creates a normal user; the role can't be chosen by the client.

## Tests

```bash
cd backend  && pytest --cov=app --cov-report=term-missing
cd frontend && npm test
```

Backend tests run against a real PostgreSQL database (`TEST_DATABASE_URL`). Results and coverage: [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md).

## Development process (TDD)

Each feature was built red â†’ green â†’ refactor, with the failing test committed before the implementation. See `git log --oneline`; for example: `test: ... (RED)` â†’ `feat: ... (GREEN)` â†’ `refactor: ...`.

## Screenshots

![Screenshot 1](docs/screenshots/screenshot-01.png)

![Screenshot 2](docs/screenshots/screenshot-02.png)

![Screenshot 3](docs/screenshots/screenshot-03.png)

![Screenshot 4](docs/screenshots/screenshot-04.png)

![Screenshot 5](docs/screenshots/screenshot-05.png)

![Screenshot 6](docs/screenshots/screenshot-06.png)

![Screenshot 7](docs/screenshots/screenshot-07.png)

![Screenshot 8](docs/screenshots/screenshot-08.png)

![Screenshot 9](docs/screenshots/screenshot-09.png)

![Screenshot 10](docs/screenshots/screenshot-10.png)

## My AI Usage

**Tool used:** Claude (Anthropic), in a single long conversation that is exported under `prompts/`.

**How I used it:**
- Planned the scope and the day-by-day schedule, and agreed the API contract before any code.
- Generated the backend and frontend test-first: I had it write the failing tests, run them, and commit them before writing the implementation, then refactor.
- Generated boilerplate: models, repositories, Pydantic schemas, React components and Tailwind styling, Docker and CI config.
- Used it to review edge cases (concurrent booking, double cancel, LIKE wildcards in search, bool-as-int in ticket validation).

**What the AI got wrong or needed correcting:**
- **Tests that "failed" for the wrong reason.** In the first events RED commit, 4 of the 27 tests passed before any code existed (for example "unknown event returns 404"), because a missing route already returns 404. The failing count was real, but those 4 tests proved nothing yet, so I treated the red step as "mostly red" rather than fully red.
- **A rate-limiting library that didn't fit.** The AI first listed `slowapi` in the requirements. A global limiter would have kept its counters across tests and broken unrelated login tests, so it was replaced with a small per-app limiter and the dependency was removed.
- **Lost work from a tool slip.** One command ended with `pkill`, which also killed the shell, so a commit in the same command never ran. The AI noticed the missing commit afterwards and redid it.
- **A misleading coverage number.** Backend coverage briefly read 61% instead of 98%. The cause was not the code: the PostgreSQL server had stopped in the sandbox, so most tests errored. Restarting the database restored the 98% result. The lesson was to check why a number changed before trusting it.
- **Frontend tests were thin at first.** The initial UI tests covered logic and components but left the pages untested (about 30% coverage), so page-level tests for the dashboard and My Bookings were added afterwards. Admin, Auth and Navbar pages are still untested.
- **Things the AI could not verify.** It had no browser, so the UI was never viewed or screenshotted by the AI, and the Docker images and GitHub Actions workflow were written but not run. I verify these myself (screenshots, `docker compose up`, a CI run on GitHub).
- **Spec gaps it decided on its own.** The brief doesn't say what happens when an admin deletes an event that has bookings, whether list endpoints return an array or a paged object, or whether admins can cancel others' bookings. The AI chose (409 `EVENT_HAS_BOOKINGS`, a paged `{items, total, page, limit}` object, and no admin override) and documented these in `docs/API_CONTRACT.md`. They are design decisions I can defend or change.

**Reflection:**
AI made a two-day deadline realistic. The biggest gains were boilerplate (models, schemas, repositories, Docker and CI config), writing many edge-case tests quickly, and the frontend styling. The part that most needed human judgement was deciding what the rules should be (how bookings stay safe under concurrent requests, what counts as a valid ticket count, who may cancel) and then checking that the tests really prove those rules. Working test-first helped here, because a failing test written before the code gave me a concrete way to check each piece of AI-written code instead of trusting it by appearance.

What I would do differently: write the concurrency tests earlier, run the Docker and CI setup as soon as it is written rather than at the end, and add tests for the admin and auth pages. I also learned to read the AI's summaries sceptically: its tests pass, but passing tests only cover what someone thought to test, so I read the booking and cancellation logic myself before submitting.

Every AI-assisted commit carries a `Co-authored-by:` trailer.

## Author

Ishan Srivastav Â· [GitHub](https://github.com/ishansrivastav-gh) Â· [LinkedIn](https://linkedin.com/in/ishan-srivastav-b58741274)

## Project layout

```
backend/   app/{api,services,repositories,models,schemas,core}, tests/, alembic/, scripts/
frontend/  src/{api,components,context,lib,pages,test}
docs/      API_CONTRACT.md, TEST_REPORT.md, STATUS.md
prompts/   raw AI session exports
```

