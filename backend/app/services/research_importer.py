"""
Research Memory Importer — imports the pre-built research SQLite databases
from the EXP10 / EXP11 / EXP12 archives into a dedicated research workspace
in the application database.

Source schema (verified from the actual archives):

  videos            (video_id TEXT, session_id, clip_name, relative_path,
                     duration_seconds, fps, total_frames, width, height,
                     sampled_frames, temporal_segments, feature_file,
                     status, error_message, created_utc)
  observations      (observation_id, video_id, observation_index,
                     source_frame_index, timestamp_seconds, feature_file,
                     token_row, keyframe_path, change_score)
  segments          (segment_id, video_id, segment_index, start_seconds,
                     end_seconds, actual_frame_count, temporal_token_file,
                     temporal_token_row, mean_descriptor, description_status)
  change_points     (change_id, video_id, timestamp_seconds,
                     relative_change_score, detection_method)
  frame_captions    (caption_id, video_id, observation_index,
                     timestamp_seconds, keyframe_path, caption_text,
                     caption_model, generated_utc)          [EXP11+]
  segment_descriptions (segment_id, video_id, segment_index, start_seconds,
                     end_seconds, description, evidence_captions,
                     description_model, status)               [EXP11+]
  video_summaries   (video_id, summary, evidence_segment_ids,
                     summary_model, status)                   [EXP11+]
  vista_qa_log      (qa_id, question, focus_video_id, answer,
                     evidence_json, retrieval_model, language_model,
                     created_utc)                             [EXP12]
  retrieval/segment_embeddings.npy  (N, 384) float32, rows aligned with
                     segment_metadata.csv                     [EXP12]

All imports are idempotent: existing records are skipped, never overwritten.
The application's existing database rows are never modified — new records
are created inside a dedicated 'Research Import' session.

IMPORTANT: zip file reading uses only Python's stdlib zipfile module.
No subprocess / shell commands are used anywhere in this module.
"""

from __future__ import annotations

import csv
import io
import json
import logging
import sqlite3
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

ArchiveType = Literal["exp10", "exp11", "exp12"]


@dataclass
class ImportReport:
    imported: int = 0
    skipped: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)


class ResearchMemoryImporter:
    """Import historical research SQLite artifacts into the application DB."""

    def __init__(self) -> None:
        # Cross-phase state: populated during _import_base, reused by the
        # EXP11 / EXP12 phases of the same import run.
        self._video_map: dict[str, int] = {}
        self._clip_map: dict[str, int] = {}

    # ── Public API ─────────────────────────────────────────────────────────────

    def import_from_archive(
        self,
        archive_path: str,
        archive_type: ArchiveType,
        db: "Session",
    ) -> ImportReport:
        """Import a research archive into the application database.

        Args:
            archive_path: Absolute path to the zip file (may contain spaces,
                e.g. 'VISTA_Experiment_10_One_Pass_Video_Memory (1).zip').
            archive_type: One of 'exp10', 'exp11', 'exp12'.
            db: Active SQLAlchemy session.

        Returns:
            ImportReport with imported / skipped / failed counts and errors.
        """
        report = ImportReport()
        archive = Path(archive_path)

        if not archive.exists():
            report.errors.append(f"Archive not found: {archive_path}")
            report.failed += 1
            return report

        try:
            if not zipfile.is_zipfile(archive):
                report.errors.append(f"Not a valid zip file: {archive_path}")
                report.failed += 1
                return report

            with tempfile.TemporaryDirectory() as tmpdir:
                # Extract the SQLite member(s) using the zipfile module only.
                sqlite_path: Path | None = None
                with zipfile.ZipFile(archive, "r") as zf:
                    for member in zf.namelist():
                        lower = member.lower()
                        if lower.endswith((".db", ".sqlite", ".sqlite3")):
                            dest = Path(tmpdir) / "source.sqlite"
                            with zf.open(member) as src, open(dest, "wb") as dst:
                                dst.write(src.read())
                            sqlite_path = dest
                            break  # first SQLite file wins

                if sqlite_path is None:
                    report.errors.append(
                        f"No .db / .sqlite file found inside {archive_path}"
                    )
                    report.failed += 1
                    return report

                conn = sqlite3.connect(str(sqlite_path))
                conn.row_factory = sqlite3.Row
                try:
                    # Base memory (videos, frames, clips, change points)
                    self._import_base(conn, db, report)

                    if archive_type in ("exp11", "exp12"):
                        self._import_language(conn, db, report)

                    if archive_type == "exp12":
                        self._import_qa(conn, db, report)
                        self._import_embeddings(archive, conn, db, report)
                finally:
                    conn.close()

        except Exception as exc:  # pylint: disable=broad-except
            report.failed += 1
            report.errors.append(f"Import error: {exc}")
            logger.exception("Research import failed for %s", archive_path)

        return report

    # ── Base memory (EXP10) ────────────────────────────────────────────────────

    def _import_base(
        self,
        src: sqlite3.Connection,
        db: "Session",
        report: ImportReport,
    ) -> None:
        """Import videos, observations (frames), segments (clips), change points."""
        from app.models.ai_memory import AIChangePoint
        from app.models.clip import Clip
        from app.models.frame import Frame
        from app.models.video import Video

        research_session = self._get_or_create_research_session(db)

        # ── Videos: src string video_id → app Video ──────────────────────────
        video_map: dict[str, int] = {}
        for row in src.execute("SELECT * FROM videos").fetchall():
            r = dict(row)
            src_vid = r.get("video_id")
            clip_name = r.get("clip_name") or src_vid
            existing = (
                db.query(Video)
                .filter(
                    Video.session_id == research_session.id,
                    Video.original_filename == clip_name,
                )
                .first()
            )
            if existing is not None:
                video_map[src_vid] = existing.id
                report.skipped += 1
                continue
            try:
                v = Video(
                    session_id=research_session.id,
                    original_filename=clip_name,
                    storage_path=r.get("relative_path") or "",
                    size_bytes=0,
                    duration=float(r.get("duration_seconds") or 0.0) or None,
                    fps=float(r.get("fps") or 0.0) or None,
                    width=int(r["width"]) if r.get("width") else None,
                    height=int(r["height"]) if r.get("height") else None,
                    upload_status="research_import",
                )
                db.add(v)
                db.flush()
                db.refresh(v)
                video_map[src_vid] = v.id
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"video {src_vid}: {exc}")
                db.rollback()
        db.commit()

        # ── Observations → Frame rows ─────────────────────────────────────────
        for row in src.execute("SELECT * FROM observations").fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            ts = float(r.get("timestamp_seconds") or 0.0)
            existing = (
                db.query(Frame)
                .filter(Frame.video_id == app_vid, Frame.timestamp == ts)
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                db.add(
                    Frame(
                        video_id=app_vid,
                        timestamp=ts,
                        # Preserve the original keyframe association
                        source_reference=r.get("keyframe_path"),
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"observation ts={ts}: {exc}")
        db.commit()

        # ── Segments → Clip rows ──────────────────────────────────────────────
        # clip_map: src segment_id → app clip id (used by EXP11/12 importers)
        clip_map = self._get_clip_map(db, video_map)
        for row in src.execute(
            "SELECT * FROM segments ORDER BY video_id, segment_index"
        ).fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            start_s = float(r.get("start_seconds") or 0.0)
            end_s = float(r.get("end_seconds") or 0.0)
            existing = (
                db.query(Clip)
                .filter(
                    Clip.video_id == app_vid,
                    Clip.start_time == start_s,
                    Clip.end_time == end_s,
                )
                .first()
            )
            if existing is not None:
                clip_map[r["segment_id"]] = existing.id
                report.skipped += 1
                continue
            try:
                c = Clip(video_id=app_vid, start_time=start_s, end_time=end_s)
                db.add(c)
                db.flush()
                db.refresh(c)
                clip_map[r["segment_id"]] = c.id
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"segment {r.get('segment_id')}: {exc}")
        db.commit()

        # ── Change points (heuristic) ────────────────────────────────────────
        for row in src.execute("SELECT * FROM change_points").fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            ts = float(r.get("timestamp_seconds") or 0.0)
            existing = (
                db.query(AIChangePoint)
                .filter(
                    AIChangePoint.video_id == app_vid,
                    AIChangePoint.timestamp == ts,
                )
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                db.add(
                    AIChangePoint(
                        video_id=app_vid,
                        timestamp=ts,
                        # Research change points are heuristic candidates,
                        # NOT ground-truth event boundaries.
                        is_heuristic=True,
                        confidence=float(r["relative_change_score"])
                        if r.get("relative_change_score") is not None
                        else None,
                        method=r.get("detection_method") or "research_import",
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"change_point ts={ts}: {exc}")
        db.commit()

        # Stash maps for later phases
        self._video_map = video_map
        self._clip_map = clip_map

    # ── Language memory (EXP11) ────────────────────────────────────────────────

    def _import_language(
        self,
        src: sqlite3.Connection,
        db: "Session",
        report: ImportReport,
    ) -> None:
        """Import frame captions, segment descriptions, video summaries."""
        from app.models.ai_memory import (
            AIFrameCaption,
            AISegmentDescription,
            AIVideoSummary,
        )

        video_map = self._video_map
        clip_map = self._clip_map

        # ── Frame captions ───────────────────────────────────────────────────
        for row in src.execute("SELECT * FROM frame_captions").fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            ts = float(r.get("timestamp_seconds") or 0.0)
            existing = (
                db.query(AIFrameCaption)
                .filter(
                    AIFrameCaption.video_id == app_vid,
                    AIFrameCaption.timestamp == ts,
                )
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                db.add(
                    AIFrameCaption(
                        video_id=app_vid,
                        timestamp=ts,
                        caption=r.get("caption_text"),
                        blip_model_id=r.get("caption_model"),
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"caption ts={ts}: {exc}")
        db.commit()

        # ── Segment descriptions ──────────────────────────────────────────────
        for row in src.execute("SELECT * FROM segment_descriptions").fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            start_s = float(r.get("start_seconds") or 0.0)
            end_s = float(r.get("end_seconds") or 0.0)
            clip_id = clip_map.get(r.get("segment_id"))
            existing = (
                db.query(AISegmentDescription)
                .filter(
                    AISegmentDescription.video_id == app_vid,
                    AISegmentDescription.start_time == start_s,
                    AISegmentDescription.end_time == end_s,
                )
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                db.add(
                    AISegmentDescription(
                        video_id=app_vid,
                        clip_id=clip_id,
                        start_time=start_s,
                        end_time=end_s,
                        description=r.get("description"),
                        source=r.get("description_model") or "qwen",
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"segment_description: {exc}")
        db.commit()

        # ── Video summaries ──────────────────────────────────────────────────
        for row in src.execute("SELECT * FROM video_summaries").fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            existing = (
                db.query(AIVideoSummary)
                .filter(AIVideoSummary.video_id == app_vid)
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                db.add(
                    AIVideoSummary(
                        video_id=app_vid,
                        summary=r.get("summary"),
                        model_id=r.get("summary_model"),
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"video_summary vid={app_vid}: {exc}")
        db.commit()

    # ── QA log + embeddings (EXP12) ─────────────────────────────────────────────

    def _import_qa(
        self,
        src: sqlite3.Connection,
        db: "Session",
        report: ImportReport,
    ) -> None:
        """Import the research QA log into AIQALog rows."""
        from app.models.ai_memory import AIQALog

        video_map = self._video_map
        research_conv = self._get_or_create_research_conversation(db)

        for row in src.execute("SELECT * FROM vista_qa_log").fetchall():
            r = dict(row)
            app_vid = video_map.get(r.get("focus_video_id"))
            if app_vid is None:
                report.skipped += 1
                continue
            question = r.get("question") or ""
            existing = (
                db.query(AIQALog)
                .filter(
                    AIQALog.conversation_id == research_conv.id,
                    AIQALog.video_id == app_vid,
                    AIQALog.question == question,
                )
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                db.add(
                    AIQALog(
                        conversation_id=research_conv.id,
                        video_id=app_vid,
                        question=question,
                        answer=r.get("answer"),
                        evidence_json=r.get("evidence_json"),
                        retrieval_ms=None,
                        model_id=r.get("language_model"),
                        abstained=False,
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"qa_log: {exc}")
        db.commit()

    def _import_embeddings(
        self,
        archive: Path,
        src: sqlite3.Connection,
        db: "Session",
        report: ImportReport,
    ) -> None:
        """Import MiniLM segment embeddings from segment_metadata.csv + .npy.

        The npy array has shape (N, 384); row i corresponds to row i of
        segment_metadata.csv, which carries the video_id / segment_id /
        start / end / description for each embedding.
        """
        import numpy as np

        from app.models.ai_memory import AISegmentEmbedding

        video_map = self._video_map
        clip_map = self._clip_map

        with zipfile.ZipFile(archive, "r") as zf:
            names = zf.namelist()
            npy_name = next(
                (n for n in names if n.endswith("segment_embeddings.npy")), None
            )
            csv_name = next(
                (n for n in names if n.endswith("segment_metadata.csv")), None
            )
            if npy_name is None or csv_name is None:
                report.errors.append(
                    "EXP12 archive missing segment_embeddings.npy or "
                    "segment_metadata.csv"
                )
                return

            with zf.open(npy_name) as f:
                emb_array = np.load(f, allow_pickle=False)
            csv_text = zf.read(csv_name).decode("utf-8")

        if emb_array.ndim != 2 or emb_array.shape[1] != 384:
            report.errors.append(f"Unexpected npy shape {emb_array.shape}")
            return

        reader = csv.DictReader(io.StringIO(csv_text))
        rows = list(reader)
        if len(rows) != emb_array.shape[0]:
            report.errors.append(
                f"Metadata rows ({len(rows)}) != embeddings ({emb_array.shape[0]})"
            )
            return

        for i, meta in enumerate(rows):
            src_vid = meta.get("video_id")
            app_vid = video_map.get(src_vid)
            if app_vid is None:
                report.skipped += 1
                continue
            start_s = float(meta.get("start_seconds") or 0.0)
            end_s = float(meta.get("end_seconds") or 0.0)
            description = (meta.get("description") or "").strip()

            vec = emb_array[i].astype(np.float32)
            emb_bytes = vec.tobytes()
            existing = (
                db.query(AISegmentEmbedding)
                .filter(
                    AISegmentEmbedding.video_id == app_vid,
                    AISegmentEmbedding.start_time == start_s,
                )
                .first()
            )
            if existing is not None:
                report.skipped += 1
                continue
            try:
                # Find the matching clip by time window
                from app.models.clip import Clip

                clip_row = (
                    db.query(Clip)
                    .filter(
                        Clip.video_id == app_vid,
                        Clip.start_time == start_s,
                        Clip.end_time == end_s,
                    )
                    .first()
                )
                app_clip_id = clip_row.id if clip_row else None

                db.add(
                    AISegmentEmbedding(
                        video_id=app_vid,
                        clip_id=app_clip_id,
                        start_time=start_s,
                        end_time=end_s,
                        embedding=emb_bytes,
                        embedding_dim=384,
                        model_id="sentence-transformers/all-MiniLM-L6-v2",
                        text_content=description or None,
                    )
                )
                report.imported += 1
            except Exception as exc:  # pylint: disable=broad-except
                report.failed += 1
                report.errors.append(f"embedding row {i}: {exc}")
        db.commit()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _get_or_create_research_session(self, db: "Session"):
        """Return (or create) the dedicated 'Research Import' workspace session."""
        from app.models.session import Session as AppSession

        session = (
            db.query(AppSession)
            .filter(AppSession.title == "Research Import")
            .first()
        )
        if session is None:
            session = AppSession(
                title="Research Import",
                description="Imported EXP10-12 research memory (read-only demo)",
            )
            db.add(session)
            db.flush()
            db.refresh(session)
        return session

    def _get_or_create_research_conversation(self, db: "Session"):
        """Return (or create) a conversation for imported QA logs."""
        from app.models.conversation import Conversation

        research_session = self._get_or_create_research_session(db)
        conv = (
            db.query(Conversation)
            .filter(
                Conversation.session_id == research_session.id,
                Conversation.title == "Research QA Log",
            )
            .first()
        )
        if conv is None:
            conv = Conversation(
                session_id=research_session.id,
                title="Research QA Log",
            )
            db.add(conv)
            db.flush()
            db.refresh(conv)
        return conv

    def _get_clip_map(self, db: "Session", video_map: dict) -> dict:
        """Return an empty clip map; populated during segment import."""
        return {}
