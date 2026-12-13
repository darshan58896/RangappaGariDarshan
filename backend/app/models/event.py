"""Event ORM model."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time_utils import UTCDateTime, utc_now

if TYPE_CHECKING:
    from app.models.booking import Booking


class Event(Base):
    """Represents a bookable event."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    event_code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    venue: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    date_time: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, index=True)
    ticket_price: Mapped[float] = mapped_column(Float, nullable=False)
    seats_available: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, default=utc_now)

    bookings: Mapped[list["Booking"]] = relationship(
        "Booking",
        back_populates="event",
        cascade="all, delete-orphan",
    )
