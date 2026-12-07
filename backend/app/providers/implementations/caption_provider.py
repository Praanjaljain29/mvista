"""
BLIP Caption Provider — backed by Salesforce/blip-image-captioning-base.

Lazy-loads the BLIP model on first use.
Returns NOT_CONFIGURED if model_id is empty; ERROR if loading fails.
Never raises at startup.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.providers.base import CaptionProvider, ProviderStatus

if TYPE_CHECKING:
    from PIL import Image as PILImage


class BLIPCaptionProvider(CaptionProvider):
    """Caption provider using Salesforce BLIP for keyframe captioning (Exp 11)."""

    def __init__(self, settings) -> None:
        self._settings = settings
        self._model = None
        self._processor = None

    def _load(self) -> None:
        """Lazy-load the BLIP model and processor onto CPU."""
        if self._model is not None:
            return
        from transformers import BlipForConditionalGeneration, BlipProcessor

        model_id = self._settings.blip_model_id
        self._processor = BlipProcessor.from_pretrained(model_id)
        self._model = BlipForConditionalGeneration.from_pretrained(model_id)
        self._model.eval()

    def get_status(self) -> ProviderStatus:
        if not self._settings.blip_model_id:
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def generate_caption(self, frame_path: str) -> str:
        """Generate a caption for a frame loaded from disk."""
        import torch
        from PIL import Image

        self._load()
        pil = Image.open(frame_path).convert("RGB")
        return self.caption_pil_image(pil)

    def caption_pil_image(self, pil_image: "PILImage.Image") -> str:
        """Generate a caption for a PIL image directly (avoids disk I/O for the pipeline)."""
        import torch

        self._load()
        inputs = self._processor(images=pil_image, return_tensors="pt")
        with torch.no_grad():
            output_ids = self._model.generate(**inputs, max_new_tokens=50)
        caption: str = self._processor.decode(output_ids[0], skip_special_tokens=True)
        return caption.strip()
