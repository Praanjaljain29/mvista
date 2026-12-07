"""
VISTA Temporal Encoder Provider — backed by Experiment 09 checkpoint.

Lazy-loads the two-layer causal TCN on first use.
Returns NOT_CONFIGURED if the checkpoint file is absent; never raises at startup.

NOTE: Temporal-order accuracy was 50% in Exp 09 — no validated temporal
reasoning is claimed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from app.providers.base import ProviderStatus, TemporalUnderstandingProvider


class VistaTemporalEncoderProvider(TemporalUnderstandingProvider):
    """Concrete temporal encoder provider backed by the EXP09 checkpoint."""

    def __init__(self, settings) -> None:
        self._settings = settings
        self._encoder = None
        self._device: str = settings.inference_device

    @property
    def _checkpoint_path(self) -> Path:
        return Path(self._settings.vista_models_dir) / self._settings.exp09_checkpoint

    def _load(self) -> None:
        """Lazy-load the temporal encoder."""
        if self._encoder is not None:
            return
        from app.ai.temporal_encoder import load_temporal_encoder

        self._encoder = load_temporal_encoder(self._checkpoint_path, device=self._device)

    def get_status(self) -> ProviderStatus:
        if not self._checkpoint_path.exists():
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def analyze_temporal(self, video_path: str, start: float, end: float) -> dict:
        """Return lightweight metadata for the temporal segment.

        Actual feature extraction is handled by encode_clip_tokens; this method
        satisfies the abstract interface and returns descriptive metadata.
        """
        return {
            "video_path": video_path,
            "start": start,
            "end": end,
            "status": self.get_status().value,
        }

    def encode_clip_tokens(self, frame_tokens_list: list[np.ndarray]) -> np.ndarray:
        """Encode a 5-frame clip into 4 temporal event tokens.

        Args:
            frame_tokens_list: list of 5 arrays each shaped (32, 512).

        Returns:
            numpy array of shape (4, 512).
        """
        import torch

        self._load()
        # Stack to (1, 5, 32, 512)
        stacked = np.stack(frame_tokens_list, axis=0)   # (5, 32, 512)
        tensor = torch.from_numpy(stacked).float().unsqueeze(0)  # (1, 5, 32, 512)
        with torch.no_grad():
            out = self._encoder.encode_clip(tensor)  # (1, 4, 512)
        return out.cpu().numpy()[0]  # (4, 512)
