"""Single place that assembles every API router under the /api prefix."""
from fastapi import APIRouter

from app.api import auth, bookings, events

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(events.router)
api_router.include_router(bookings.router)
