"""Booking and seat-management Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.schemas.event import EventResponse


class BookingRequest(BaseModel):
    """Payload for booking tickets for an event."""

    tickets: StrictInt = Field(..., ge=1)


class AddSeatsRequest(BaseModel):
    """Payload for adding seats to an event (Admin only)."""

    seats: StrictInt = Field(..., ge=1)


class BookingResponse(BaseModel):
    """Serialized booking record including nested event summary."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventResponse
