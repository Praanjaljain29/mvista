from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings


def _resolve_database_url(url: str) -> str:
    """
    If the SQLite URL uses a relative path (sqlite:///./...), resolve it
    against the repo root (two levels above this file: app/ -> backend/ -> repo).
    This keeps the database in the same place whether the process is started
    from backend/, repo root, or via Alembic.
    """
    if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
        relative_part = url[len("sqlite:///"):]
        if not Path(relative_part).is_absolute():
            repo_root = Path(__file__).resolve().parents[2]
            abs_path = (repo_root / relative_part).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{abs_path}"
    return url


_resolved_url = _resolve_database_url(settings.database_url)

engine = create_engine(
    _resolved_url,
    connect_args={"check_same_thread": False},
)


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    # Import all models so metadata is populated before create_all
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    # Resolve data_dir the same way as the DB path
    raw_data_dir = settings.data_dir
    if not Path(raw_data_dir).is_absolute():
        repo_root = Path(__file__).resolve().parents[2]
        data_dir = (repo_root / raw_data_dir).resolve()
    else:
        data_dir = Path(raw_data_dir)

    for subdir in ("videos", "sessions", "thumbnails", "previews", "exports", "logs"):
        (data_dir / subdir).mkdir(parents=True, exist_ok=True)
