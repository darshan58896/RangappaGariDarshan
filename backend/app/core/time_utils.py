"""UTC datetime utilities and SQLAlchemy TypeDecorator for timezone-safe persistence."""

from datetime import UTC, date, datetime, time

from sqlalchemy import DateTime, TypeDecorator


def utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(UTC)


def ensure_utc(value: datetime) -> datetime:
    """Convert a naive or offset datetime into a timezone-aware UTC datetime."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def parse_date_bound(raw: str, is_end: bool = False) -> datetime:
    """Parse an ISO date or datetime string into a UTC-aware datetime bound."""
    cleaned = raw.strip()
    if "T" not in cleaned and " " not in cleaned and ":" not in cleaned:
        parsed_date = date.fromisoformat(cleaned)
        bound_time = time.max if is_end else time.min
        return datetime.combine(parsed_date, bound_time, tzinfo=UTC)
    parsed_dt = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
    return ensure_utc(parsed_dt)


class UTCDateTime(TypeDecorator):
    """Stores UTC datetimes reliably in databases without native TZ support (e.g. SQLite)."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> datetime | None:
        if value is None:
            return None
        utc_dt = ensure_utc(value)
        if dialect.name == "sqlite":
            return utc_dt.replace(tzinfo=None)
        return utc_dt

    def process_result_value(self, value: datetime | None, _dialect) -> datetime | None:
        if value is None:
            return None
        return ensure_utc(value)
