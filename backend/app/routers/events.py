"""Event management and search API endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse, EventSearchParams, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Create a new event (Admin only)."""
    event = EventService(db).create_event(payload)
    return EventResponse.model_validate(event)


@router.get("", response_model=list[EventResponse])
def list_upcoming_events(
    include_past: bool = Query(default=False),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """List all upcoming events (or include past events when requested)."""
    events = EventService(db).list_upcoming_events(include_past=include_past)
    return [EventResponse.model_validate(item) for item in events]


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = Query(default=None),
    venue: str | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[EventResponse]:
    """Search upcoming events by name, venue, category, date range, or price range."""
    filters = EventSearchParams(
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
    )
    events = EventService(db).search_events(filters)
    return [EventResponse.model_validate(item) for item in events]


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> EventResponse:
    """Update an existing event's details (Admin only)."""
    event = EventService(db).update_event(event_id, payload)
    return EventResponse.model_validate(event)


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> dict[str, str]:
    """Delete an event by ID (Admin only)."""
    EventService(db).delete_event(event_id)
    return {"message": "Event deleted successfully."}
