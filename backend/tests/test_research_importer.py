"""Tests for the research memory importer (EXP10-12 archives).

Builds a minimal ZIP containing a SQLite database that follows the
real research schema (as documented in research_importer.py), then
verifies import idempotency.
"""

import sqlite3
import tempfile
import time
import zipfile
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def _create_research_archive() -> Path:
    """Build a minimal research archive ZIP with the expected schema and data."""
    temp_dir = Path(tempfile.mkdtemp())
    db_path = temp_dir / "memory_with_language.sqlite"
    zip_path = temp_dir / "test_research.zip"

    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    # Schema mirrors the real research databases (see research_importer.py).
    cur.executescript(
        """
        CREATE TABLE videos (
            video_id TEXT PRIMARY KEY,
            session_id TEXT,
            clip_name TEXT,
            relative_path TEXT,
            duration_seconds REAL,
            fps REAL,
            total_frames INTEGER,
            width INTEGER,
            height INTEGER,
            sampled_frames INTEGER,
            temporal_segments INTEGER,
            feature_file TEXT,
            status TEXT,
            error_message TEXT,
            created_utc TEXT
        );
        CREATE TABLE observations (
            observation_id INTEGER PRIMARY KEY,
            video_id TEXT,
            observation_index INTEGER,
            source_frame_index INTEGER,
            timestamp_seconds REAL,
            feature_file TEXT,
            token_row INTEGER,
            keyframe_path TEXT,
            change_score REAL
        );
        CREATE TABLE segments (
            segment_id INTEGER PRIMARY KEY,
            video_id TEXT,
            segment_index INTEGER,
            start_seconds REAL,
            end_seconds REAL,
            actual_frame_count INTEGER,
            temporal_token_file TEXT,
            temporal_token_row INTEGER,
            mean_descriptor TEXT,
            description_status TEXT
        );
        CREATE TABLE change_points (
            change_id INTEGER PRIMARY KEY,
            video_id TEXT,
            timestamp_seconds REAL,
            relative_change_score REAL,
            detection_method TEXT
        );
        CREATE TABLE frame_captions (
            caption_id INTEGER PRIMARY KEY,
            video_id TEXT,
            observation_index INTEGER,
            timestamp_seconds REAL,
            keyframe_path TEXT,
            caption_text TEXT,
            caption_model TEXT,
            generated_utc TEXT
        );
        CREATE TABLE segment_descriptions (
            segment_id INTEGER PRIMARY KEY,
            video_id TEXT,
            segment_index INTEGER,
            start_seconds REAL,
            end_seconds REAL,
            description TEXT,
            evidence_captions TEXT,
            description_model TEXT,
            status TEXT
        );
        CREATE TABLE video_summaries (
            video_id TEXT PRIMARY KEY,
            summary TEXT,
            evidence_segment_ids TEXT,
            summary_model TEXT,
            status TEXT
        );
        """
    )

    cur.execute(
        "INSERT INTO videos VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            "vid_001",
            "s_001",
            "v_ApplyEyeMakeup_g08_c01.avi",
            "clips/v_ApplyEyeMakeup_g08_c01.avi",
            10.5,
            25.0,
            263,
            320,
            240,
            15,
            3,
            "features/vid_001.npz",
            "complete",
            None,
            "2024-01-01T12:00:00",
        ),
    )

    cur.execute(
        "INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?)",
        (1, "vid_001", 0, 0, 0.0, "features/vid_001.npz", 0, "keyframes/vid_001/f0000.jpg", 1.0),
    )
    cur.execute(
        "INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?)",
        (2, "vid_001", 1, 30, 2.0, "features/vid_001.npz", 1, "keyframes/vid_001/f0001.jpg", 0.42),
    )

    cur.execute(
        "INSERT INTO segments VALUES (?,?,?,?,?,?,?,?,?,?)",
        (1, "vid_001", 0, 0.0, 3.5, 35, "tokens/vid_001.npz", 0, "tok_0", "complete"),
    )
    cur.execute(
        "INSERT INTO segments VALUES (?,?,?,?,?,?,?,?,?,?)",
        (2, "vid_001", 1, 3.5, 10.5, 105, "tokens/vid_001.npz", 1, "tok_1", "complete"),
    )

    cur.execute(
        "INSERT INTO change_points VALUES (?,?,?,?,?)",
        (1, "vid_001", 3.5, 0.42, "cosine_distance"),
    )

    cur.execute(
        "INSERT INTO frame_captions VALUES (?,?,?,?,?,?,?,?)",
        (1, "vid_001", 0, 0.0, "keyframes/vid_001/f0000.jpg",
         "a woman applying eye makeup", "blip-image-captioning-base",
         "2024-01-01T12:00:01"),
    )

    cur.execute(
        "INSERT INTO segment_descriptions VALUES (?,?,?,?,?,?,?,?,?)",
        (1, "vid_001", 0, 0.0, 3.5,
         "The person begins applying eye makeup in front of a mirror.",
         "[1]", "qwen2.5-0.5b-instruct", "complete"),
    )

    cur.execute(
        "INSERT INTO video_summaries VALUES (?,?,?,?,?)",
        ("vid_001", "A short clip of a person applying eye makeup.",
         "[1,2]", "qwen2.5-0.5b-instruct", "complete"),
    )

    conn.commit()
    conn.close()

    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.write(db_path, arcname="memory_with_language.sqlite")

    return zip_path


def test_import_idempotency():
    """Importing the same archive twice must be idempotent."""
    from app.database import Base
    from app.services.research_importer import ResearchMemoryImporter

    zip_path = _create_research_archive()

    temp_db = Path(tempfile.mktemp(suffix=".db"))
    engine = create_engine(f"sqlite:///{temp_db}")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    try:
        # First import
        importer = ResearchMemoryImporter()
        r1 = importer.import_from_archive(str(zip_path), "exp11", db)

        assert r1.imported >= 1, f"First import should import items, got {r1}"
        assert r1.failed == 0, f"First import should not fail, errors: {r1.errors}"

        # Second import (idempotency)
        r2 = importer.import_from_archive(str(zip_path), "exp11", db)

        assert r2.imported == 0, f"Second import imported {r2.imported} new items"
        assert r2.skipped >= r1.imported, (
            f"Second import skipped {r2.skipped}, expected >= {r1.imported}"
        )
    finally:
        db.close()
        engine.dispose()
        time.sleep(0.2)
        for p in (temp_db, temp_db.with_suffix(".db-journal"), zip_path):
            try:
                if p.exists():
                    p.unlink()
            except PermissionError:
                pass
        try:
            if zip_path.parent.exists():
                zip_path.parent.rmdir()
        except OSError:
            pass
