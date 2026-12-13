"""Booking and seat-allocation API endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.user import User
from app.schemas.booking import AddSeatsRequest, BookingRequest, BookingResponse
from app.schemas.event import EventResponse
from app.services.booking_service import BookingService

router = APIRouter(tags=["Bookings"])


@router.post(
    "/api/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event_tickets(
    event_id: int,
    payload: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingResponse:
    """Book one or more tickets for an upcoming event."""
    booking = BookingService(db).book_tickets(event_id, current_user, payload.tickets)
    return BookingResponse.model_validate(booking)


@router.post("/api/events/{event_id}/add-seats", response_model=EventResponse)
def add_event_seats(
    event_id: int,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Add seats to an event (Admin only)."""
    event = BookingService(db).add_seats(event_id, payload.seats)
    return EventResponse.model_validate(event)


@router.get("/api/bookings/me", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[BookingResponse]:
    """List bookings made by the currently logged-in user."""
    bookings = BookingService(db).list_user_bookings(current_user)
    return [BookingResponse.model_validate(item) for item in bookings]


@router.post("/api/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_my_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingResponse:
    """Cancel a booking owned by the logged-in user before the event starts."""
    booking = BookingService(db).cancel_booking(booking_id, current_user)
    return BookingResponse.model_validate(booking)
