"""
AI processing pipeline for a single video (Experiment 10 → 11 → 12 chain).

run_ai_pipeline() is designed to be called as a FastAPI BackgroundTask.
Each stage is idempotent: it checks the AIProcessingState row before doing
work and skips stages that are already marked complete.

Stage order:
  EXP08 visual encoding → EXP09 temporal encoding →
  EXP11 caption generation → EXP11 summary generation →
  EXP12 embedding indexing

No GPU is used anywhere — all inference runs on CPU.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def run_ai_pipeline(db: "Session", video_id: int, settings) -> None:  # noqa: C901
    """Execute the full AI processing pipeline for one video.

    Idempotent: safe to call multiple times on the same video_id.
    Failures in individual stages are logged and recorded as job errors
    but do not abort subsequent stages.
    """
    from app.models.ai_memory import (
        AIFrameCaption,
        AIProcessingState,
        AIVideoSummary,
    )
    from app.models.clip import Clip
    from app.models.frame import Frame
    from app.models.video import Video
    from app.providers.registry import registry
    from app.services import job_service

    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        logger.error("run_ai_pipeline: video %d not found", video_id)
        return

    # ── Ensure AIProcessingState row ─────────────────────────────────────────
    state = (
        db.query(AIProcessingState)
        .filter(AIProcessingState.video_id == video_id)
        .first()
    )
    if state is None:
        state = AIProcessingState(video_id=video_id)
        db.add(state)
        db.commit()
        db.refresh(state)

    video_path = video.storage_path

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _touch_state() -> None:
        state.updated_at = datetime.utcnow()
        db.commit()

    # ── Stage A: Visual encoding ──────────────────────────────────────────────
    if not state.visual_encoded:
        ai_job = job_service.create_job(db, video_id, "ai_visual_encoding")
        try:
            job_service.start_job(db, ai_job.id)

            visual_provider = registry.get("frame_analysis")
            from app.providers.base import ProviderStatus

            if visual_provider is None or visual_provider.get_status() != ProviderStatus.CONFIGURED:
                raise RuntimeError(
                    "Visual encoder provider is not configured — "
                    "checkpoint may be missing."
                )

            from app.ai.preprocessing import sample_frames_1fps

            frames_data = sample_frames_1fps(video_path, image_size=256)
            if not frames_data:
                raise RuntimeError("No frames extracted from video — file may be corrupt.")

            # frame_tokens_cache: frame_id -> np.ndarray (32, 512)
            frame_tokens_cache: dict[int, object] = {}
            for timestamp, pil_image in frames_data:
                # Avoid duplicate Frame rows for the same video+timestamp
                existing_frame = (
                    db.query(Frame)
                    .filter(Frame.video_id == video_id, Frame.timestamp == timestamp)
                    .first()
                )
                if existing_frame is None:
                    frame_row = Frame(video_id=video_id, timestamp=timestamp)
                    db.add(frame_row)
                    db.flush()
                    db.refresh(frame_row)
                    existing_frame = frame_row

                tokens = visual_provider.encode_frame_tensor(pil_image)  # (32, 512)
                frame_tokens_cache[existing_frame.id] = tokens

            db.commit()

            # Store frame tokens cache as a session attribute for subsequent stages
            # (the cache lives only for the duration of this function call)
            state.visual_encoded = True
            _touch_state()
            job_service.complete_job(db, ai_job.id)
            logger.info("Visual encoding complete for video %d (%d frames)", video_id, len(frames_data))

        except Exception as exc:
            logger.error("Visual encoding failed for video %d: %s", video_id, exc)
            try:
                job_service.fail_job(db, ai_job.id, str(exc))
            except Exception:
                pass
            # Cannot proceed without visual features
            return

    # Reload frame tokens for downstream stages (always needed)
    all_frames = (
        db.query(Frame)
        .filter(Frame.video_id == video_id)
        .order_by(Frame.timestamp.asc())
        .all()
    )
    frame_timestamps = [f.timestamp for f in all_frames]

    # ── Stage B: Temporal encoding ────────────────────────────────────────────
    if not state.temporal_encoded:
        ai_job = job_service.create_job(db, video_id, "ai_temporal_encoding")
        try:
            job_service.start_job(db, ai_job.id)

            temporal_provider = registry.get("temporal_understanding")
            from app.providers.base import ProviderStatus

            if temporal_provider is None or temporal_provider.get_status() != ProviderStatus.CONFIGURED:
                raise RuntimeError("Temporal encoder provider is not configured.")

            visual_provider = registry.get("frame_analysis")
            if visual_provider is None or visual_provider.get_status() != ProviderStatus.CONFIGURED:
                raise RuntimeError("Visual encoder required for temporal stage.")

            from app.ai.preprocessing import build_temporal_chunks, sample_frames_1fps

            # Re-encode frames to get tokens (idempotent — cheap CPU operation)
            frames_data = sample_frames_1fps(video_path, image_size=256)
            tokens_by_ts: dict[float, object] = {}
            for ts, pil_img in frames_data:
                tokens_by_ts[ts] = visual_provider.encode_frame_tensor(pil_img)

            chunks = build_temporal_chunks(frame_timestamps, chunk_size=5, stride=5)
            for chunk_indices in chunks:
                frame_rows_in_chunk = [all_frames[i] for i in chunk_indices]
                # Collect tokens for the chunk frames
                chunk_tokens = []
                for fr in frame_rows_in_chunk:
                    tok = tokens_by_ts.get(fr.timestamp)
                    if tok is None:
                        import numpy as np
                        tok = visual_provider.encode_frame_tensor(
                            _load_pil_blank()
                        )
                    chunk_tokens.append(tok)

                _clip_tokens = temporal_provider.encode_clip_tokens(chunk_tokens)  # (4,512)

                start_ts = frame_rows_in_chunk[0].timestamp
                end_ts = frame_rows_in_chunk[-1].timestamp

                # Avoid duplicate Clip rows
                existing_clip = (
                    db.query(Clip)
                    .filter(
                        Clip.video_id == video_id,
                        Clip.start_time == start_ts,
                        Clip.end_time == end_ts,
                    )
                    .first()
                )
                if existing_clip is None:
                    clip_row = Clip(
                        video_id=video_id,
                        start_time=start_ts,
                        end_time=end_ts,
                    )
                    db.add(clip_row)
                    db.flush()

            db.commit()
            state.temporal_encoded = True
            _touch_state()
            job_service.complete_job(db, ai_job.id)
            logger.info("Temporal encoding complete for video %d", video_id)

        except Exception as exc:
            logger.error("Temporal encoding failed for video %d: %s", video_id, exc)
            try:
                job_service.fail_job(db, ai_job.id, str(exc))
            except Exception:
                pass
            # Temporal failure is non-fatal — continue to captioning

    # ── Stage C: Caption generation ───────────────────────────────────────────
    if not state.captions_generated:
        ai_job = job_service.create_job(db, video_id, "ai_caption_generation")
        try:
            job_service.start_job(db, ai_job.id)

            caption_provider = registry.get("caption")
            from app.providers.base import ProviderStatus

            if caption_provider is None or caption_provider.get_status() != ProviderStatus.CONFIGURED:
                raise RuntimeError("Caption provider is not configured.")

            clips = (
                db.query(Clip)
                .filter(Clip.video_id == video_id)
                .order_by(Clip.start_time.asc())
                .all()
            )

            if not clips:
                # Fall back to per-frame captioning when no clips exist
                from app.ai.preprocessing import sample_frames_1fps

                frames_data = sample_frames_1fps(video_path, image_size=256)
                for ts, pil_img in frames_data:
                    fr = (
                        db.query(Frame)
                        .filter(Frame.video_id == video_id, Frame.timestamp == ts)
                        .first()
                    )
                    frame_id = fr.id if fr else None
                    existing = (
                        db.query(AIFrameCaption)
                        .filter(
                            AIFrameCaption.video_id == video_id,
                            AIFrameCaption.timestamp == ts,
                        )
                        .first()
                    )
                    if existing is None:
                        cap_text = caption_provider.caption_pil_image(pil_img)
                        cap_row = AIFrameCaption(
                            video_id=video_id,
                            frame_id=frame_id,
                            timestamp=ts,
                            caption=cap_text,
                            blip_model_id=settings.blip_model_id,
                        )
                        db.add(cap_row)
                db.commit()

            else:
                from app.ai.preprocessing import extract_frames_at_timestamps

                for clip in clips:
                    # Use the middle frame of the clip as the keyframe
                    mid_ts = (clip.start_time + clip.end_time) / 2.0
                    fr = (
                        db.query(Frame)
                        .filter(Frame.video_id == video_id)
                        .order_by(
                            (Frame.timestamp - mid_ts) * (Frame.timestamp - mid_ts)
                        )
                        .first()
                    )
                    frame_id = fr.id if fr else None
                    keyframe_ts = fr.timestamp if fr else clip.start_time

                    existing = (
                        db.query(AIFrameCaption)
                        .filter(
                            AIFrameCaption.video_id == video_id,
                            AIFrameCaption.timestamp == keyframe_ts,
                        )
                        .first()
                    )
                    if existing is not None:
                        continue

                    pil_images = extract_frames_at_timestamps(
                        video_path, [keyframe_ts], image_size=256
                    )
                    if not pil_images:
                        continue

                    cap_text = caption_provider.caption_pil_image(pil_images[0])
                    cap_row = AIFrameCaption(
                        video_id=video_id,
                        frame_id=frame_id,
                        timestamp=keyframe_ts,
                        caption=cap_text,
                        blip_model_id=settings.blip_model_id,
                    )
                    db.add(cap_row)

                db.commit()

            state.captions_generated = True
            _touch_state()
            job_service.complete_job(db, ai_job.id)
            logger.info("Caption generation complete for video %d", video_id)

        except Exception as exc:
            logger.error("Caption generation failed for video %d: %s", video_id, exc)
            try:
                job_service.fail_job(db, ai_job.id, str(exc))
            except Exception:
                pass
            # Non-fatal — continue to summary

    # ── Stage D: Summary generation ───────────────────────────────────────────
    if not state.summary_generated:
        ai_job = job_service.create_job(db, video_id, "ai_summary_generation")
        try:
            job_service.start_job(db, ai_job.id)

            language_provider = registry.get("language_model")
            from app.providers.base import ProviderStatus

            if language_provider is None or language_provider.get_status() != ProviderStatus.CONFIGURED:
                raise RuntimeError("Language model provider is not configured.")

            captions = (
                db.query(AIFrameCaption)
                .filter(AIFrameCaption.video_id == video_id)
                .order_by(AIFrameCaption.timestamp.asc())
                .all()
            )
            if not captions:
                raise RuntimeError("No captions found — cannot generate summary.")

            captions_text = "\n".join(
                f"[{c.timestamp:.1f}s] {c.caption}" for c in captions if c.caption
            )
            summary_text = language_provider.generate_summary(
                captions_text, video.original_filename
            )

            # Upsert: one summary per video
            existing_summary = (
                db.query(AIVideoSummary)
                .filter(AIVideoSummary.video_id == video_id)
                .first()
            )
            if existing_summary is None:
                db.add(
                    AIVideoSummary(
                        video_id=video_id,
                        summary=summary_text,
                        model_id=settings.qwen_model_id,
                    )
                )
            else:
                existing_summary.summary = summary_text
                existing_summary.model_id = settings.qwen_model_id

            db.commit()
            state.summary_generated = True
            _touch_state()
            job_service.complete_job(db, ai_job.id)
            logger.info("Summary generation complete for video %d", video_id)

        except Exception as exc:
            logger.error("Summary generation failed for video %d: %s", video_id, exc)
            try:
                job_service.fail_job(db, ai_job.id, str(exc))
            except Exception:
                pass
            # Non-fatal — continue to embedding

    # ── Stage E: Embedding indexing ───────────────────────────────────────────
    if not state.embeddings_indexed:
        ai_job = job_service.create_job(db, video_id, "ai_embedding_indexing")
        try:
            job_service.start_job(db, ai_job.id)

            retrieval_provider = registry.get("retrieval")
            from app.providers.base import ProviderStatus

            if retrieval_provider is None or retrieval_provider.get_status() != ProviderStatus.CONFIGURED:
                raise RuntimeError("Retrieval provider is not configured.")

            captions = (
                db.query(AIFrameCaption)
                .filter(AIFrameCaption.video_id == video_id)
                .order_by(AIFrameCaption.timestamp.asc())
                .all()
            )
            if not captions:
                raise RuntimeError("No captions to embed.")

            for cap in captions:
                if not cap.caption:
                    continue
                # Embed and index
                embedding = retrieval_provider._embed_query(cap.caption)
                retrieval_provider.add_to_index(
                    db=db,
                    video_id=video_id,
                    source_type="frame_caption",
                    source_id=cap.id,
                    timestamp=cap.timestamp or 0.0,
                    text_content=cap.caption,
                    embedding=embedding,
                )

            db.commit()
            state.embeddings_indexed = True
            _touch_state()
            job_service.complete_job(db, ai_job.id)
            logger.info("Embedding indexing complete for video %d", video_id)

        except Exception as exc:
            logger.error("Embedding indexing failed for video %d: %s", video_id, exc)
            try:
                job_service.fail_job(db, ai_job.id, str(exc))
            except Exception:
                pass


def _load_pil_blank() -> "object":
    """Return a blank 256×256 RGB PIL image — used as a fallback for missing frames."""
    from PIL import Image
    import numpy as np

    return Image.fromarray(
        (128 * np.ones((256, 256, 3), dtype=np.uint8))
    )


def run_ai_pipeline_isolated(video_id: int, settings) -> None:
    """Entry point for background tasks — opens its own DB session.

    This avoids the 'detached instance' / 'closed session' errors that occur
    when the request-scoped session is passed directly to a background task.
    """
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        run_ai_pipeline(db, video_id, settings)
    finally:
        db.close()
