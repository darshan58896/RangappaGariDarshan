"""Database seeding helper for initial admin account and sample upcoming events."""

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.core.time_utils import utc_now
from app.models.event import Event
from app.models.user import User


def seed_initial_data(db: Session) -> None:
    """Seed a default admin user and sample upcoming events when absent."""
    admin_exists = db.scalar(select(User).where(User.email == settings.admin_email))
    if admin_exists is None:
        db.add(
            User(
                name=settings.admin_name,
                email=settings.admin_email,
                password_hash=hash_password(settings.admin_password),
                role="admin",
            )
        )

    has_events = db.scalar(select(Event.id).limit(1))
    if has_events is None:
        now = utc_now()
        sample_events = [
            Event(
                event_code="CON-2026-01",
                name="Midnight Symphony Live",
                venue="Grand Symphony Hall",
                category="concert",
                date_time=now + timedelta(days=5, hours=3),
                ticket_price=79.00,
                seats_available=120,
            ),
            Event(
                event_code="TECH-2026-02",
                name="Global Python & AI Summit",
                venue="Metro Convention Center",
                category="conference",
                date_time=now + timedelta(days=10, hours=1),
                ticket_price=199.00,
                seats_available=250,
            ),
            Event(
                event_code="SPT-2026-03",
                name="City Derby Championship Final",
                venue="National Olympic Stadium",
                category="sports",
                date_time=now + timedelta(days=14, hours=4),
                ticket_price=65.00,
                seats_available=400,
            ),
            Event(
                event_code="THT-2026-04",
                name="The Glass Horizon",
                venue="Royal Playhouse Theatre",
                category="theatre",
                date_time=now + timedelta(days=18, hours=2),
                ticket_price=54.50,
                seats_available=85,
            ),
            Event(
                event_code="CON-2026-05",
                name="Neon Pulse Electronic Festival",
                venue="Harborfront Pavilion",
                category="concert",
                date_time=now + timedelta(days=24, hours=5),
                ticket_price=95.00,
                seats_available=18,
            ),
            Event(
                event_code="TECH-2026-06",
                name="Cloud Native Architecture Forum",
                venue="Innovation Hub Auditorium",
                category="conference",
                date_time=now + timedelta(days=30),
                ticket_price=149.00,
                seats_available=0,
            ),
        ]
        db.add_all(sample_events)

    db.commit()
