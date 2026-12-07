import re
import uuid
from pathlib import Path


def ensure_data_dirs(data_dir: str) -> None:
    """Create all required data subdirectories."""
    base = Path(data_dir)
    for subdir in ("videos", "sessions", "thumbnails", "previews", "exports", "logs"):
        (base / subdir).mkdir(parents=True, exist_ok=True)


def safe_filename(original: str) -> str:
    """Return a collision-safe filename: {uuid4}_{sanitized_stem}{ext}."""
    p = Path(original)
    stem = p.stem
    ext = p.suffix
    sanitized = re.sub(r"[^a-zA-Z0-9.\-]", "_", stem)
    return f"{uuid.uuid4()}_{sanitized}{ext}"


def video_storage_path(data_dir: str, session_id: int, filename: str) -> Path:
    """Return the full path where a video file should be stored."""
    return Path(data_dir) / "videos" / str(session_id) / filename


def thumbnail_dir(data_dir: str, video_id: int) -> Path:
    """Return the thumbnail directory for a given video."""
    return Path(data_dir) / "thumbnails" / str(video_id)


def preview_dir(data_dir: str, video_id: int) -> Path:
    """Return the preview directory for a given video."""
    return Path(data_dir) / "previews" / str(video_id)


def get_storage_usage(data_dir: str) -> int:
    """Recursively sum file sizes under data_dir. Returns total bytes."""
    base = Path(data_dir)
    if not base.exists():
        return 0
    return sum(f.stat().st_size for f in base.rglob("*") if f.is_file())
