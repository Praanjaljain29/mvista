"""
BLIP Caption Provider — loads from local project path, zero HuggingFace hub calls.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from app.providers.base import CaptionProvider, ProviderStatus

if TYPE_CHECKING:
    from PIL import Image as PILImage


class BLIPCaptionProvider(CaptionProvider):

    def __init__(self, settings) -> None:
        self._settings = settings
        self._model = None
        self._processor = None

    @property
    def _model_path(self) -> Path:
        return Path(self._settings.vista_models_dir) / "models" / "blip"

    def _load(self) -> None:
        if self._model is not None:
            return
        from transformers import BlipForConditionalGeneration, BlipProcessor
        path = str(self._model_path)
        self._processor = BlipProcessor.from_pretrained(path, local_files_only=True)
        self._model = BlipForConditionalGeneration.from_pretrained(path, local_files_only=True)
        self._model.eval()

    def get_status(self) -> ProviderStatus:
        if not self._model_path.exists():
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def generate_caption(self, frame_path: str) -> str:
        from PIL import Image
        self._load()
        pil = Image.open(frame_path).convert("RGB")
        return self.caption_pil_image(pil)

    def caption_pil_image(self, pil_image: "PILImage.Image") -> str:
        import torch
        self._load()
        inputs = self._processor(images=pil_image, return_tensors="pt")
        with torch.no_grad():
            output_ids = self._model.generate(**inputs, max_new_tokens=50)
        return self._processor.decode(output_ids[0], skip_special_tokens=True).strip()
