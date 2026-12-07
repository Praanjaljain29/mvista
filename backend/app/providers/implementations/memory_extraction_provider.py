"""
VISTA Memory Extraction Provider — orchestration wrapper for Exp 10.

This provider is a thin status/metadata wrapper. The actual frame-by-frame
extraction pipeline lives in the pipeline service. get_status() reflects
whether both upstream checkpoints (EXP08 + EXP09) are present.
"""

from __future__ import annotations

from pathlib import Path

from app.providers.base import MemoryExtractionProvider, ProviderStatus


class VistaMemoryExtractionProvider(MemoryExtractionProvider):
    """Memory extraction provider that checks EXP08 + EXP09 checkpoint availability."""

    def __init__(self, settings) -> None:
        self._settings = settings

    @property
    def _exp08_path(self) -> Path:
        return Path(self._settings.vista_models_dir) / self._settings.exp08_checkpoint

    @property
    def _exp09_path(self) -> Path:
        return Path(self._settings.vista_models_dir) / self._settings.exp09_checkpoint

    def get_status(self) -> ProviderStatus:
        if self._exp08_path.exists() and self._exp09_path.exists():
            return ProviderStatus.CONFIGURED
        return ProviderStatus.NOT_CONFIGURED

    def extract_memory(self, video_path: str) -> dict:
        """Return metadata describing the extraction that would be performed.

        Actual extraction (1 fps sampling → EXP08 visual features →
        EXP09 temporal chunks → SQLite memory) is handled by the pipeline
        service, not this method.
        """
        return {
            "video_path": video_path,
            "status": self.get_status().value,
            "exp08_available": self._exp08_path.exists(),
            "exp09_available": self._exp09_path.exists(),
            "note": "Full extraction is performed by the pipeline service.",
        }
