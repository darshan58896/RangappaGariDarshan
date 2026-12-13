"""Event Pydantic request and response schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.time_utils import ensure_utc


def _strip_non_empty(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be blank.")
    return cleaned


class EventCreate(BaseModel):
    """Payload for creating a new event (Admin only)."""

    event_code: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=200)
    venue: str = Field(..., min_length=1, max_length=200)
    category: str = Field(..., min_length=1, max_length=80)
    date_time: datetime
    ticket_price: float = Field(..., ge=0)
    seats_available: int = Field(..., ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str) -> str:
        return _strip_non_empty(value, "Event code").upper()

    @field_validator("name", "venue", "category")
    @classmethod
    def clean_text_fields(cls, value: str) -> str:
        return _strip_non_empty(value, "Field")

    @field_validator("date_time")
    @classmethod
    def normalize_date_time(cls, value: datetime) -> datetime:
        return ensure_utc(value)


class EventUpdate(BaseModel):
    """Payload for updating an existing event (Admin only)."""

    event_code: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    date_time: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_non_empty(value, "Event code").upper()

    @field_validator("name", "venue", "category")
    @classmethod
    def clean_text_fields(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_non_empty(value, "Field")

    @field_validator("date_time")
    @classmethod
    def normalize_date_time(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        return ensure_utc(value)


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
