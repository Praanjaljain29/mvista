"""
Hybrid Retrieval Provider — Experiment 12.

Combines dense MiniLM embeddings with SQLite FTS5 search using
Reciprocal Rank Fusion (RRF). Always filters by video_id.

Returns NOT_CONFIGURED if model_id is empty; ERROR if loading fails.
Never raises at startup.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

from app.providers.base import ProviderStatus, RetrievalProvider

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

# k constant for Reciprocal Rank Fusion
_RRF_K = 60


class HybridRetrievalProvider(RetrievalProvider):
    """Hybrid dense+sparse retrieval with RRF fusion (Exp 12)."""

    def __init__(self, settings) -> None:
        self._settings = settings
        self._embedder = None

    def _load(self) -> None:
        """Lazy-load MiniLM from local project path — no hub calls."""
        if self._embedder is not None:
            return
        from pathlib import Path
        import torch
        from transformers import AutoTokenizer, AutoModel

        model_path = str(Path(self._settings.vista_models_dir) / "models" / "minilm")
        self._tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        self._minilm_model = AutoModel.from_pretrained(model_path, local_files_only=True)
        self._minilm_model.eval()
        self._embedder = True  # mark as loaded

    def get_status(self) -> ProviderStatus:
        from pathlib import Path
        model_path = Path(self._settings.vista_models_dir) / "models" / "minilm"
        if not model_path.exists():
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def _embed_query(self, query: str) -> np.ndarray:
        """Return a 384-dim unit-normalised query vector using MiniLM directly."""
        import torch

        inputs = self._tokenizer(query, return_tensors="pt", truncation=True, max_length=512, padding=True)
        with torch.no_grad():
            outputs = self._minilm_model(**inputs)
        # Mean pooling
        token_embeddings = outputs.last_hidden_state
        attention_mask = inputs["attention_mask"]
        input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        vec = (token_embeddings * input_mask_expanded).sum(1) / input_mask_expanded.sum(1).clamp(min=1e-9)
        vec = vec[0].numpy().astype(np.float32)
        # Normalise
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Cosine similarity between two pre-normalised vectors."""
        return float(np.dot(a, b))

    def retrieve(self, query: str, context: dict) -> list[dict]:
        """Retrieve ranked evidence segments for a query within a single video.

        Args:
            query: Natural-language question.
            context: Must contain 'video_id' (int) and 'db' (SQLAlchemy Session).

        Returns:
            Up to 10 result dicts with keys:
                source_type, source_id, timestamp, text_content, score, video_id.
        """
        from sqlalchemy import text

        from app.models.ai_memory import AISegmentEmbedding

        video_id: int = context["video_id"]
        db: "Session" = context["db"]

        query_vec = self._embed_query(query)

        # ── Dense retrieval ───────────────────────────────────────────────
        rows = (
            db.query(AISegmentEmbedding)
            .filter(AISegmentEmbedding.video_id == video_id)
            .all()
        )

        dense_scores: list[tuple[int, float, dict]] = []
        for row in rows:
            stored_vec = np.frombuffer(row.embedding, dtype=np.float32)
            # Normalise stored vector before computing similarity
            norm = np.linalg.norm(stored_vec)
            if norm > 0:
                stored_vec = stored_vec / norm
            sim = self._cosine_similarity(query_vec, stored_vec)
            dense_scores.append(
                (
                    row.id,
                    sim,
                    {
                        "source_type": "embedding",
                        "source_id": row.id,
                        "timestamp": row.start_time,
                        "text_content": row.text_content or "",
                        "video_id": video_id,
                    },
                )
            )
        dense_scores.sort(key=lambda x: x[1], reverse=True)
        dense_top20 = dense_scores[:20]

        # ── FTS5 retrieval ────────────────────────────────────────────────
        fts_results: list[tuple[int, int, dict]] = []  # (rowid, rank, meta)
        try:
            fts_rows = db.execute(
                text(
                    "SELECT rowid, rank, source_id, source_type, timestamp, content "
                    "FROM ai_text_search "
                    "WHERE ai_text_search MATCH :q AND video_id = :vid "
                    "ORDER BY rank LIMIT 20"
                ),
                {"q": query, "vid": str(video_id)},
            ).fetchall()
            for i, fts_row in enumerate(fts_rows):
                fts_results.append(
                    (
                        fts_row[0],  # rowid
                        i,           # rank (0-indexed, lower = better)
                        {
                            "source_type": fts_row[3] or "fts",
                            "source_id": fts_row[2],
                            "timestamp": fts_row[4],
                            "text_content": fts_row[5] or "",
                            "video_id": video_id,
                        },
                    )
                )
        except Exception:
            # FTS table may not be populated yet — degrade gracefully
            fts_results = []

        # ── Reciprocal Rank Fusion ────────────────────────────────────────
        # Build a combined score map keyed by (source_type, source_id)
        rrf_scores: dict[tuple, float] = {}
        rrf_meta: dict[tuple, dict] = {}

        for rank_i, (row_id, sim, meta) in enumerate(dense_top20):
            key = ("embedding", row_id)
            rrf_scores[key] = rrf_scores.get(key, 0.0) + 1.0 / (_RRF_K + rank_i + 1)
            rrf_meta[key] = meta

        for rank_i, (rowid, _fts_rank, meta) in enumerate(fts_results):
            key = ("fts", rowid)
            rrf_scores[key] = rrf_scores.get(key, 0.0) + 1.0 / (_RRF_K + rank_i + 1)
            # If the same segment appeared in both lists, prefer the richer meta
            if key not in rrf_meta:
                rrf_meta[key] = meta

        # Sort by fused score and return top-10
        sorted_keys = sorted(rrf_scores, key=lambda k: rrf_scores[k], reverse=True)
        results = []
        for key in sorted_keys[:10]:
            entry = dict(rrf_meta[key])
            entry["score"] = rrf_scores[key]
            results.append(entry)

        return results

    def add_to_index(
        self,
        db: "Session",
        video_id: int,
        source_type: str,
        source_id: int,
        timestamp: float,
        text_content: str,
        embedding: np.ndarray,
    ) -> None:
        """Index a text segment: insert into FTS5 table and embedding table.

        Args:
            db: Active SQLAlchemy session.
            video_id: ID of the video this segment belongs to.
            source_type: e.g. 'caption', 'description', 'summary'.
            source_id: ID of the source row in its own table.
            timestamp: Start time of the segment in seconds.
            text_content: Text that was embedded.
            embedding: 384-dim float32 numpy array.
        """
        from sqlalchemy import text

        from app.models.ai_memory import AISegmentEmbedding

        # Insert into FTS5 virtual table
        db.execute(
            text(
                "INSERT INTO ai_text_search "
                "(content, video_id, source_id, source_type, timestamp) "
                "VALUES (:content, :video_id, :source_id, :source_type, :timestamp)"
            ),
            {
                "content": text_content,
                "video_id": str(video_id),
                "source_id": str(source_id),
                "source_type": source_type,
                "timestamp": str(timestamp),
            },
        )

        # Insert AISegmentEmbedding row
        emb_row = AISegmentEmbedding(
            video_id=video_id,
            start_time=timestamp,
            embedding=embedding.astype(np.float32).tobytes(),
            embedding_dim=len(embedding),
            model_id=self._settings.minilm_model_id,
            text_content=text_content,
        )
        db.add(emb_row)
        db.flush()
