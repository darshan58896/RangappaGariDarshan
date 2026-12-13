"""Event Pydantic request and response schemas."""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.core.time_utils import ensure_utc


def _strip_non_empty(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Field cannot be blank.")
    return cleaned


def _normalize_event_code(value: str) -> str:
    return _strip_non_empty(value).upper()


EventCodeStr = Annotated[str, Field(min_length=1, max_length=64), AfterValidator(_normalize_event_code)]
NonEmptyNameStr = Annotated[str, Field(min_length=1, max_length=200), AfterValidator(_strip_non_empty)]
NonEmptyCategoryStr = Annotated[str, Field(min_length=1, max_length=80), AfterValidator(_strip_non_empty)]
UTCDateTimeInput = Annotated[datetime, AfterValidator(ensure_utc)]


class EventCreate(BaseModel):
    """Payload for creating a new event (Admin only)."""

    event_code: EventCodeStr
    name: NonEmptyNameStr
    venue: NonEmptyNameStr
    category: NonEmptyCategoryStr
    date_time: UTCDateTimeInput
    ticket_price: float = Field(..., ge=0)
    seats_available: int = Field(..., ge=0)


class EventUpdate(BaseModel):
    """Payload for updating an existing event (Admin only)."""

    event_code: EventCodeStr | None = None
    name: NonEmptyNameStr | None = None
    venue: NonEmptyNameStr | None = None
    category: NonEmptyCategoryStr | None = None
    date_time: UTCDateTimeInput | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)


class EventSearchParams(BaseModel):
    """Query criteria for filtering events."""

    name: str | None = None
    venue: str | None = None
    category: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, ge=0)


class EventResponse(BaseModel):
    """Serialized event representation."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int
    created_at: datetime
