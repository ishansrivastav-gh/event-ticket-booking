"""FastAPI application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.core.middleware import SecurityHeadersMiddleware
from app.core.rate_limit import RateLimiter


def create_app() -> FastAPI:
    app = FastAPI(
        title="Event Ticket Booking API",
        description="Browse events, book and cancel tickets. Admins manage events.",
        version="1.0.0",
    )
    settings = get_settings()
    register_error_handlers(app)
    app.state.login_limiter = RateLimiter(limit=10, window_seconds=60)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router)

    @app.get("/health", tags=["meta"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
