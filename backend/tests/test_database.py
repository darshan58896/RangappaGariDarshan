import pytest

from app.core.database import _build_engine


@pytest.mark.parametrize(
    "database_url",
    [
        "postgres://user:password@localhost/eventhub",
        "postgresql://user:password@localhost/eventhub",
        "postgresql+psycopg://user:password@localhost/eventhub",
    ],
)
def test_postgresql_urls_use_psycopg_driver(database_url: str) -> None:
    engine = _build_engine(database_url)
    try:
        assert engine.url.drivername == "postgresql+psycopg"
    finally:
        engine.dispose()
