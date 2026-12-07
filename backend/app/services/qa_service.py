"""
VideoQA Service — Experiment 12 conversational QA with hybrid retrieval.

Implements evidence-grounded question answering for a specific video.
Retrieval is ALWAYS scoped to the given video_id — results from other
videos are never mixed in.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

# Abstention signal returned by Qwen when it cannot answer
_ABSTENTION_PHRASES = [
    "i cannot find",
    "i don't have information",
    "i do not have information",
    "not enough information",
    "insufficient evidence",
    "i can't find",
    "no information",
]

_ABSTAIN_REPLY = (
    "I do not have information about that in the stored memory for this video."
)


@dataclass
class QAAnswer:
    answer: str
    evidence: list[dict] = field(default_factory=list)
    abstained: bool = False
    retrieval_ms: float = 0.0


class VideoQAService:
    """Answer questions about a specific video using hybrid retrieval + Qwen."""

    def answer(
        self,
        db: "Session",
        conversation_id: int,
        video_id: int,
        question: str,
    ) -> QAAnswer:
        """Answer a question about a video, grounded in its stored memory.

        Args:
            db: Active SQLAlchemy session.
            conversation_id: ID of the conversation this Q&A belongs to.
            video_id: The video to restrict retrieval to.
            question: The user's question string.

        Returns:
            QAAnswer with answer, evidence, abstained flag, and retrieval timing.
        """
        from app.models.ai_memory import AIQALog
        from app.models.message import Message
        from app.providers.base import ProviderStatus
        from app.providers.registry import registry

        # ── Load conversation history (last 10 messages) ─────────────────────
        history = self._load_history(db, conversation_id, limit=10)

        # ── Retrieve evidence scoped to video_id ─────────────────────────────
        retrieval_provider = registry.get("retrieval")
        if retrieval_provider is None:
            return QAAnswer(
                answer=_ABSTAIN_REPLY,
                abstained=True,
                retrieval_ms=0.0,
            )

        t0 = time.time()
        try:
            evidence = retrieval_provider.retrieve(
                query=question,
                context={"video_id": video_id, "db": db},
            )
        except Exception as exc:
            logger.warning("Retrieval failed for video %d: %s", video_id, exc)
            evidence = []
        retrieval_ms = (time.time() - t0) * 1000.0

        # ── Abstain when no evidence is found ─────────────────────────────────
        if not evidence:
            qa_answer = QAAnswer(
                answer=_ABSTAIN_REPLY,
                evidence=[],
                abstained=True,
                retrieval_ms=retrieval_ms,
            )
            self._log(db, conversation_id, video_id, question, qa_answer)
            return qa_answer

        # ── Build grounding context from top-5 results ────────────────────────
        top_evidence = evidence[:5]
        grounding_lines: list[str] = []
        for i, item in enumerate(top_evidence, start=1):
            ts = item.get("timestamp")
            ts_str = f"{ts:.1f}s" if ts is not None else "?"
            src_type = item.get("source_type", "")
            text = item.get("text_content", "")
            grounding_lines.append(f"[{i}] ({ts_str}) [{src_type}] {text}")
        grounding_context = "\n".join(grounding_lines)

        # ── Call Qwen for grounded answer ─────────────────────────────────────
        language_provider = registry.get("language_model")
        answer_text = _ABSTAIN_REPLY
        abstained = False

        if language_provider is None or language_provider.get_status() != ProviderStatus.CONFIGURED:
            # Language model not available — summarise evidence directly
            answer_text = (
                "Based on the stored video memory:\n" + grounding_context
            )
        else:
            try:
                answer_text = language_provider.answer_question(
                    question=question,
                    evidence_text=grounding_context,
                    history=history,
                )
                # Heuristic abstention check
                if any(
                    phrase in answer_text.lower() for phrase in _ABSTENTION_PHRASES
                ):
                    abstained = True
            except Exception as exc:
                logger.warning("Language model failed for video %d: %s", video_id, exc)
                answer_text = "Based on the stored video memory:\n" + grounding_context

        qa_answer = QAAnswer(
            answer=answer_text,
            evidence=top_evidence,
            abstained=abstained,
            retrieval_ms=retrieval_ms,
        )
        self._log(db, conversation_id, video_id, question, qa_answer)
        return qa_answer

    # ── Private helpers ───────────────────────────────────────────────────────

    def _load_history(
        self, db: "Session", conversation_id: int, limit: int = 10
    ) -> list[dict]:
        """Return the last N messages as [{role, content}, ...] dicts."""
        from app.models.message import Message

        messages = (
            db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )
        # Reverse so they are in chronological order
        messages = list(reversed(messages))
        return [{"role": m.role, "content": m.content} for m in messages]

    def _log(
        self,
        db: "Session",
        conversation_id: int,
        video_id: int,
        question: str,
        qa_answer: QAAnswer,
    ) -> None:
        """Persist a QA exchange to the AIQALog table."""
        from app.models.ai_memory import AIQALog
        from app.providers.registry import registry

        lang_provider = registry.get("language_model")
        model_id = None
        try:
            if lang_provider is not None:
                from app.providers.base import ProviderStatus
                if lang_provider.get_status() == ProviderStatus.CONFIGURED:
                    from app.config import settings
                    model_id = settings.qwen_model_id
        except Exception:
            pass

        try:
            log_row = AIQALog(
                conversation_id=conversation_id,
                video_id=video_id,
                question=question,
                answer=qa_answer.answer,
                evidence_json=json.dumps(qa_answer.evidence),
                retrieval_ms=qa_answer.retrieval_ms,
                model_id=model_id,
                abstained=qa_answer.abstained,
                created_at=datetime.utcnow(),
            )
            db.add(log_row)
            db.commit()
        except Exception as exc:
            logger.warning("Failed to log QA exchange: %s", exc)
            db.rollback()
