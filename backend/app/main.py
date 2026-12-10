"""FastAPI application factory."""
from fastapi import FastAPI

from app.core.errors import register_error_handlers


def create_app() -> FastAPI:
    app = FastAPI(
        title="Event Ticket Booking API",
        description="Browse events, book and cancel tickets. Admins manage events.",
        version="1.0.0",
    )

    register_error_handlers(app)

    @app.get("/health", tags=["meta"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
