"""Event service encapsulating CRUD, uniqueness rules, and search filtering."""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.time_utils import parse_date_bound, utc_now
from app.models.event import Event
from app.schemas.event import EventCreate, EventSearchParams, EventUpdate


class EventService:
    """Handles event management and search business logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_event_or_404(self, event_id: int) -> Event:
        """Fetch an event by ID or raise HTTP 404."""
        event = self.db.get(Event, event_id)
        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with id {event_id} was not found.",
            )
        return event

    def _ensure_unique_event_code(self, event_code: str, exclude_event_id: int | None = None) -> None:
        stmt = select(Event).where(Event.event_code == event_code)
        if exclude_event_id is not None:
            stmt = stmt.where(Event.id != exclude_event_id)
        existing = self.db.scalar(stmt)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Event code '{event_code}' already exists.",
            )

    def create_event(self, payload: EventCreate) -> Event:
        """Create a new event after verifying event_code uniqueness."""
        self._ensure_unique_event_code(payload.event_code)
        event = Event(**payload.model_dump())
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def list_upcoming_events(self, include_past: bool = False) -> list[Event]:
        """Return upcoming events (or all events if include_past=True) sorted chronologically."""
        stmt = select(Event)
        if not include_past:
            stmt = stmt.where(Event.date_time > utc_now())
        stmt = stmt.order_by(Event.date_time.asc())
        return list(self.db.scalars(stmt).all())

    def search_events(self, filters: EventSearchParams) -> list[Event]:
        """Search upcoming events by name, venue, category, date range, and price range."""
        stmt = select(Event).where(Event.date_time > utc_now())

        if filters.name:
            stmt = stmt.where(Event.name.ilike(f"%{filters.name.strip()}%"))
        if filters.venue:
            stmt = stmt.where(Event.venue.ilike(f"%{filters.venue.strip()}%"))
        if filters.category:
            stmt = stmt.where(Event.category.ilike(filters.category.strip()))
        if filters.min_price is not None:
            stmt = stmt.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            stmt = stmt.where(Event.ticket_price <= filters.max_price)

        if filters.start_date:
            try:
                start_dt = parse_date_bound(filters.start_date, is_end=False)
            except ValueError as exc:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Invalid start_date format. Use ISO 8601 date or datetime.",
                ) from exc
            stmt = stmt.where(Event.date_time >= start_dt)

        if filters.end_date:
            try:
                end_dt = parse_date_bound(filters.end_date, is_end=True)
            except ValueError as exc:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Invalid end_date format. Use ISO 8601 date or datetime.",
                ) from exc
            stmt = stmt.where(Event.date_time <= end_dt)

        stmt = stmt.order_by(Event.date_time.asc())
        return list(self.db.scalars(stmt).all())

    def update_event(self, event_id: int, payload: EventUpdate) -> Event:
        """Update fields on an existing event while enforcing unique event codes."""
        event = self.get_event_or_404(event_id)
        updates = payload.model_dump(exclude_unset=True)

        if "event_code" in updates and updates["event_code"] is not None:
            self._ensure_unique_event_code(updates["event_code"], exclude_event_id=event.id)

        for field_name, value in updates.items():
            setattr(event, field_name, value)

        self.db.commit()
        self.db.refresh(event)
        return event

    def delete_event(self, event_id: int) -> None:
        """Delete an event by ID."""
        event = self.get_event_or_404(event_id)
        self.db.delete(event)
        self.db.commit()
