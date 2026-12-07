"""
SmolVLM2 Video Understanding Provider — placeholder stub.

This is a placeholder for future SmolVLM2 integration. The provider will
become functional once a SmolVLM2 checkpoint is configured via the
SMOLVLM2_CHECKPOINT setting. Until then it always returns NOT_CONFIGURED
so the app boots cleanly without it.
"""

from __future__ import annotations

from app.providers.base import ProviderStatus, VideoUnderstandingProvider


class SmolVLM2Provider(VideoUnderstandingProvider):
    """Stub provider for SmolVLM2. Returns NOT_CONFIGURED until a checkpoint is set."""

    def __init__(self, settings) -> None:
        self._settings = settings

    def get_status(self) -> ProviderStatus:
        # Always NOT_CONFIGURED until a checkpoint is provided and loaded
        return ProviderStatus.NOT_CONFIGURED

    def analyze_video(self, video_path: str) -> dict:
        """Placeholder — returns empty dict until SmolVLM2 is configured."""
        return {}
