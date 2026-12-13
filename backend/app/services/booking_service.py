"""Booking service encapsulating ticket reservation, seat addition, and cancellation."""

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.core.time_utils import utc_now
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.services.event_service import EventService


class BookingService:
    """Handles ticket booking, seat capacity updates, and cancellations."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.event_service = EventService(db)

    def book_tickets(self, event_id: int, user: User, tickets: int) -> Booking:
        """Reserve tickets for an upcoming event and atomically decrement seats_available."""
        event = self.event_service.get_event_or_404(event_id)

        if event.date_time <= utc_now():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Past or already started events cannot be booked.",
            )

        # Atomic conditional update prevents overselling under concurrent bookings.
        result = self.db.execute(
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough seats available. Only {event.seats_available} left.",
            )

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=round(float(event.ticket_price) * tickets, 2),
            status="confirmed",
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        # Ensure relationship is populated on returned instance.
        return self._get_booking_with_event_or_404(booking.id)

    def add_seats(self, event_id: int, seats: int) -> Event:
        """Increase available seats for an event (Admin only)."""
        event = self.event_service.get_event_or_404(event_id)
        event.seats_available += seats
        self.db.commit()
        self.db.refresh(event)
        return event

    def list_user_bookings(self, user: User) -> list[Booking]:
        """Return all bookings belonging to the authenticated user."""
        stmt = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.user_id == user.id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.db.scalars(stmt).all())

    def cancel_booking(self, booking_id: int, user: User) -> Booking:
        """Cancel a booking owned by the user before the event starts and restore seats."""
        booking = self._get_booking_with_event_or_404(booking_id)

        if booking.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only cancel your own bookings.",
            )

        if booking.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking is already cancelled.",
            )

        if booking.event.date_time <= utc_now():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel a booking after the event has started.",
            )

        booking.status = "cancelled"
        booking.event.seats_available += booking.tickets
        self.db.commit()
        self.db.refresh(booking)
        return self._get_booking_with_event_or_404(booking.id)

    def _get_booking_with_event_or_404(self, booking_id: int) -> Booking:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.id == booking_id)
        )
        booking = self.db.scalar(stmt)
        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking with id {booking_id} was not found.",
            )
        return booking
