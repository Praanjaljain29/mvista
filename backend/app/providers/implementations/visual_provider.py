"""
VISTA Visual Encoder Provider — backed by Experiment 08 checkpoint.

Lazy-loads the MobileNetV4-Conv-S student encoder on first use.
Returns NOT_CONFIGURED if the checkpoint file is absent; never raises at startup.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from app.providers.base import FrameAnalysisProvider, ProviderStatus

if TYPE_CHECKING:
    from PIL import Image as PILImage


class VistaVisualEncoderProvider(FrameAnalysisProvider):
    """Concrete visual encoder provider backed by the EXP08 checkpoint."""

    def __init__(self, settings) -> None:
        self._settings = settings
        self._encoder = None
        self._transform = None
        self._device: str = settings.inference_device

    @property
    def _checkpoint_path(self) -> Path:
        return Path(self._settings.vista_models_dir) / self._settings.exp08_checkpoint

    def _load(self) -> None:
        """Lazy-load the encoder and preprocessing transform."""
        if self._encoder is not None:
            return
        from app.ai.visual_encoder import get_preprocessing_transform, load_visual_encoder

        self._encoder = load_visual_encoder(self._checkpoint_path, device=self._device)
        self._transform = get_preprocessing_transform(image_size=256)

    def get_status(self) -> ProviderStatus:
        if not self._checkpoint_path.exists():
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def analyze_frame(self, frame_path: str) -> dict:
        """Load a frame from disk and return its visual tokens.

        Returns:
            dict with 'visual_tokens' (list) and 'token_shape' ([1, 32, 512]).
        """
        import torch
        from PIL import Image

        self._load()
        pil = Image.open(frame_path).convert("RGB")
        tensor = self._transform(pil).unsqueeze(0)  # (1, 3, H, W)
        with torch.no_grad():
            tokens = self._encoder.encode_frame(tensor)  # (1, 32, 512)
        return {
            "visual_tokens": tokens.cpu().numpy().tolist(),
            "token_shape": [1, 32, 512],
        }

    def encode_frame_tensor(self, pil_image: "PILImage.Image") -> np.ndarray:
        """Encode a PIL image and return a (32, 512) numpy array.

        Intended for internal pipeline use — avoids disk I/O.
        """
        import torch

        self._load()
        tensor = self._transform(pil_image).unsqueeze(0)  # (1, 3, H, W)
        with torch.no_grad():
            tokens = self._encoder.encode_frame(tensor)  # (1, 32, 512)
        return tokens.cpu().numpy()[0]  # (32, 512)
