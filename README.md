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

**Tool:** Claude (Anthropic), used for the whole project. The full conversation is in `prompts/`.

I first planned to split the work across three AI tools (Claude, Gemini and Antigravity) so a daily limit wouldn't stop me. I dropped that idea and used only Claude, because three tools working on one repo risked mismatched code and a messy git history, and the deadline was short.

**How I used it**
- **Planning:** I asked it to break the assignment into a must-have checklist, suggest extra features and set a day-by-day schedule. I agreed the API contract (`docs/API_CONTRACT.md`) before any code was written.
- **Test-first development:** for each feature, Claude wrote the failing tests, ran them to show they failed, and committed them as a separate RED commit. It then wrote the implementation (GREEN) and cleaned it up (REFACTOR). I checked the commit history to confirm that order.
- **Code and config:** it generated the models, repositories, services, Pydantic schemas, the React components and Tailwind styling, plus the Docker, CI and Alembic setup.
- **Edge cases:** I used it to think through concurrent bookings, double cancellation, `%` and `_` in search text, and a boolean being accepted as a ticket count.
- **Running it:** it ran the migration, seed and both test suites in its own environment and I ran the app on my own machine with Docker.

**Where the AI was wrong, or I had to fix things**
- **Empty app on first run.** After `docker compose up` my events page was empty. The seed step was manual and easy to miss. I reported it, and the fix was to make the Docker backend seed the demo data on start.
- **Weak first tests.** In the first events RED commit, 4 of 27 tests already passed with no code (for example "unknown event gives 404"), because a missing route returns 404 anyway. Those tests proved nothing yet.
- **A library that didn't fit.** It first added `slowapi` for login rate limiting. A global limiter would have kept counts between tests and broken unrelated ones, so it was replaced with a small per-app limiter.
- **A slip with real cost.** One command used `pkill` and killed the shell, so a commit in the same command never ran. A coverage figure also dropped to 61% because the test database had stopped, not because of the code. In both cases the AI only noticed after the fact.
- **Things it couldn't check.** It had no browser and no Docker, so it never saw the UI. I ran Docker and took the screenshots myself. **[confirm: add "and the CI run passed on GitHub" once the Actions tab is green]**
- **Spec gaps it decided on its own.** The brief doesn't say what happens when an admin deletes an event that has bookings, whether lists return an array or a paged object, or whether admins can cancel others' bookings. Claude chose 409 `EVENT_HAS_BOOKINGS`, a paged `{items, total, page, limit}` response, and no admin override. They're documented in `docs/API_CONTRACT.md`.
- **Gaps in the tests.** The Admin, Auth and Navbar pages have no frontend tests yet, so frontend coverage is about 57%.

**Reflection**
AI saved me the most time on boilerplate, on writing many edge-case tests, and on the frontend styling. What it couldn't do for me was decide what the rules should be and check that the tests really prove them. Writing the failing test first gave me something concrete to check each piece of generated code against, instead of just trusting it. **[confirm: only keep the next sentence if you've done it]** I read the booking and cancellation logic myself, and I can explain why seats are taken with a single guarded SQL `UPDATE` and not a read-then-write.

If I did it again, I would write the concurrency tests earlier, run Docker and CI as soon as they were written, and test the admin and auth pages. I also learned that passing tests only cover what someone thought to test, and that the AI's summaries need checking against what actually ran.

Every AI-assisted commit has a `Co-authored-by:` trailer.
## Author

Ishan Srivastav Â· [GitHub](https://github.com/ishansrivastav-gh) Â· [LinkedIn](https://linkedin.com/in/ishan-srivastav-b58741274)

## Project layout

```
backend/   app/{api,services,repositories,models,schemas,core}, tests/, alembic/, scripts/
frontend/  src/{api,components,context,lib,pages,test}
docs/      API_CONTRACT.md, TEST_REPORT.md, STATUS.md
prompts/   raw AI session exports
```

