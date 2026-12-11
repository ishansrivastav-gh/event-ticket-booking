# Boxoffice: Event Ticket Booking System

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
| Ticket count | Whole number ≥ 1 and ≤ seats left, else `400 INVALID_TICKET_COUNT` and seats are unchanged |
| Sold out / past | `409 SOLD_OUT`; started events return `400 EVENT_ALREADY_STARTED` |
| Booking record | user, event, tickets, total (price at booking time × tickets), timestamp, status |
| Cancellation | Owner only, before the event starts, seats returned, never twice |

## Architecture

```
React SPA ──HTTP/JSON──> FastAPI routers ──> services (business rules) ──> repositories ──> PostgreSQL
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
docker compose up --build
docker compose exec backend python -m scripts.seed
```

App: http://localhost:5173 · API: http://localhost:8000 · Swagger: http://localhost:8000/docs

### Option B: manually

Requirements: Python 3.12, Node 22, PostgreSQL 16.

```bash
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

Each feature was built red → green → refactor, with the failing test committed before the implementation. See `git log --oneline`; for example: `test: ... (RED)` → `feat: ... (GREEN)` → `refactor: ...`.

## Screenshots

> TODO before submitting: run the app, then add screenshots to `docs/screenshots/` and link them here: login, events dashboard with filters, booking modal, My Bookings, admin panel, mobile view.

## My AI Usage

**Tool used:** Claude (Anthropic), in a single long conversation that is exported under `prompts/`.

**How I used it:**
- Planned the scope and the day-by-day schedule, and agreed the API contract before any code.
- Generated the backend and frontend test-first: I had it write the failing tests, run them, and commit them before writing the implementation, then refactor.
- Generated boilerplate: models, repositories, Pydantic schemas, React components and Tailwind styling, Docker and CI config.
- Used it to review edge cases (concurrent booking, double cancel, LIKE wildcards in search, bool-as-int in ticket validation).

**What the AI got wrong or needed correcting:** *(fill this in honestly after your own review: for example, anything you had to fix, change or disagree with.)*

**Reflection:** *(write this in your own words: how AI changed your workflow, what you verified yourself, what you'd do differently.)*

Every AI-assisted commit carries a `Co-authored-by:` trailer.

## Project layout

```
backend/   app/{api,services,repositories,models,schemas,core}, tests/, alembic/, scripts/
frontend/  src/{api,components,context,lib,pages,test}
docs/      API_CONTRACT.md, TEST_REPORT.md, STATUS.md
prompts/   raw AI session exports
```
