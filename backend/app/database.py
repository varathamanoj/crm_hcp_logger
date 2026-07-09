"""
Database engine + session management (SQLAlchemy 2.0 style).

Supports three backends via DATABASE_URL:
  - SQLite    (default, zero-setup local dev)  sqlite:///./crm_hcp.db
  - Postgres  (production)                     postgresql+psycopg2://...
  - MySQL     (production)                     mysql+pymysql://...
"""
import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

settings = get_settings()

_url = make_url(settings.database_url)
_is_sqlite = _url.get_backend_name() == "sqlite"

_engine_kwargs: dict = {"pool_pre_ping": True}

if _is_sqlite:
    # SQLite needs this relaxed so the connection can be shared across the
    # request-scoped sessions FastAPI creates on different threads.
    _engine_kwargs = {"connect_args": {"check_same_thread": False}}

    # Auto-create the containing directory for the db file (e.g. if
    # DATABASE_URL points at ./data/crm_hcp.db). SQLite itself creates the
    # .db file on first connection, so no need to touch the file directly -
    # it just needs the parent directory to already exist.
    db_path = _url.database
    if db_path and db_path not in (":memory:", ""):
        parent_dir = os.path.dirname(db_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

engine = create_engine(settings.database_url, **_engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create tables if they don't exist. Called on app startup."""
    from app.models import db_models  # noqa: F401  (ensure model is registered)

    Base.metadata.create_all(bind=engine)
