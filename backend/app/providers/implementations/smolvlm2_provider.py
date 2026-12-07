"""
SmolVLM2 Video Understanding Provider — EXPERIMENTAL / PARTIAL LoRA.

Optional experimental provider built on the SmolVLM2-256M-Video-Instruct
base model with a partially-trained LoRA adapter from the UCF101 partial
experiment. It is DISABLED BY DEFAULT and never replaces the primary
VISTA pipeline (Experiments 08-12). It is registered separately under
'smolvlm2_experimental' and is never the default provider for user
video queries.

Known limitations (see docs/smolvlm2-experiment.md):
  - Training was interrupted (1,503 of a planned full epoch).
  - The training loop mixed train/val/test UCF101 splits, so the reported
    72.66% label-hit score is NOT a valid held-out benchmark.
  - CPU inference has NOT been benchmarked.

All heavy imports (torch, transformers, peft) are performed lazily inside
_ensure_loaded(), so nothing is imported or downloaded when the provider
is disabled.
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from app.providers.base import ProviderStatus, VideoUnderstandingProvider

logger = logging.getLogger(__name__)

PROVIDER_LABEL = "SmolVLM2 — Experimental / Partial LoRA"

# Static record describing the UCF101 partial experiment checkpoint.
CHECKPOINT_RECORD: dict = {
    "base_model": "HuggingFaceTB/SmolVLM2-256M-Video-Instruct",
    "adapter_type": "LoRA",
    "lora_r": 8,
    "lora_alpha": 16,
    "lora_dropout": 0.05,
    "target_modules": ["v_proj", "k_proj", "o_proj", "q_proj"],
    "peft_version": "0.22.0",
    "training_dataset": "UCF101 (partial — split contamination present)",
    "training_steps_completed": 1503,
    "training_status": "interrupted_partial_training",
    "epochs_planned": 1,
    "evaluation_note": (
        "Reported 72.66% fine-tuned label-hit score is NOT a valid "
        "held-out benchmark: training processed train/val/test paths "
        "simultaneously. True held-out performance is unknown."
    ),
    "cpu_tested": False,
}

_LIMITATIONS = [
    "Training was interrupted before one full epoch (1,503 steps completed).",
    "Training data mixed train/val/test UCF101 splits — evaluation score "
    "is not a valid held-out benchmark.",
    "CPU inference has not been benchmarked on this machine.",
    "Experimental comparison point only — does not replace the VISTA "
    "Experiments 08-12 pipeline.",
]


class SmolVLM2Provider(VideoUnderstandingProvider):
    """Experimental SmolVLM2 + partial LoRA adapter video provider.

    Constructor mirrors the other VISTA providers (a settings object),
    but also accepts explicit overrides so the registration helper and
    tests can wire it without global settings.
    """

    PROVIDER_LABEL = PROVIDER_LABEL

    def __init__(
        self,
        adapter_path: str | None = None,
        base_model_id: str | None = None,
        device: str | None = None,
        enabled: bool | None = None,
        settings=None,
    ) -> None:
        # Fill any gaps from the application settings when provided.
        if settings is not None:
            if adapter_path is None:
                adapter_path = getattr(settings, "smolvlm2_adapter_path", "")
            if base_model_id is None:
                base_model_id = getattr(
                    settings, "smolvlm2_base_model_id",
                    "HuggingFaceTB/SmolVLM2-256M-Video-Instruct",
                )
            if device is None:
                device = getattr(settings, "inference_device", "cpu")
            if enabled is None:
                enabled = bool(getattr(settings, "smolvlm2_enabled", False))

        self._adapter_path = adapter_path or ""
        self._base_model_id = base_model_id or (
            "HuggingFaceTB/SmolVLM2-256M-Video-Instruct"
        )
        self._device = device or "cpu"
        self._enabled = bool(enabled)

        self._model = None
        self._processor = None
        self._load_time_s: float | None = None
        self._load_error: str | None = None

    # ── Status / metadata ─────────────────────────────────────────────────────

    def get_status(self) -> ProviderStatus:
        if not self._enabled:
            return ProviderStatus.NOT_CONFIGURED
        if not self._adapter_path:
            return ProviderStatus.NOT_CONFIGURED
        adapter_dir = Path(self._adapter_path)
        if not (adapter_dir / "adapter_config.json").exists():
            return ProviderStatus.NOT_CONFIGURED
        if self._load_error is not None:
            return ProviderStatus.ERROR
        return ProviderStatus.CONFIGURED

    def get_capabilities(self) -> list[str]:
        return [
            "video_action_classification_experimental",
            "frame_description_experimental",
        ]

    def get_checkpoint_record(self) -> dict:
        return dict(CHECKPOINT_RECORD)

    # ── Lazy loading ─────────────────────────────────────────────────────────

    def _ensure_loaded(self) -> None:
        """Load base model + LoRA adapter + processor on first use.

        Validates that the adapter's declared base model matches the
        configured base model ID before loading anything heavy.
        """
        if self._model is not None:
            return

        t0 = time.time()
        adapter_dir = Path(self._adapter_path)

        config_path = adapter_dir / "adapter_config.json"
        weights_path = adapter_dir / "adapter_model.safetensors"
        if not config_path.exists() or not weights_path.exists():
            raise FileNotFoundError(
                f"LoRA adapter incomplete at {adapter_dir}: needs "
                "adapter_config.json and adapter_model.safetensors"
            )

        with open(config_path, "r", encoding="utf-8") as fh:
            adapter_cfg = json.load(fh)
        declared_base = adapter_cfg.get("base_model_name_or_path")
        if declared_base != self._base_model_id:
            raise ValueError(
                "Adapter base model mismatch: adapter declares "
                f"'{declared_base}' but '{self._base_model_id}' is configured"
            )

        # Heavy imports are deferred to here — nothing loads when disabled.
        import torch
        from peft import PeftModel
        from transformers import AutoModelForVision2Seq, AutoProcessor

        try:
            base = AutoModelForVision2Seq.from_pretrained(
                self._base_model_id,
                torch_dtype=torch.float32,
            )
            base.to(self._device)
            model = PeftModel.from_pretrained(base, str(adapter_dir))
            model.eval()
            processor = AutoProcessor.from_pretrained(self._base_model_id)

            self._model = model
            self._processor = processor
            self._load_time_s = time.time() - t0
        except Exception as exc:  # pylint: disable=broad-except
            self._load_error = str(exc)
            logger.exception("SmolVLM2 adapter load failed")
            raise

    # ── Inference ────────────────────────────────────────────────────────────

    @staticmethod
    def _extract_middle_frame(video_path: str):
        """Decode and return the middle frame of a video as a BGR ndarray."""
        import cv2

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        try:
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            target = max(frame_count // 2, 0)
            cap.set(cv2.CAP_PROP_POS_FRAMES, target)
            ret, frame = cap.read()
            if not ret or frame is None:
                # Fall back to the first frame
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = cap.read()
                if not ret or frame is None:
                    raise ValueError(f"No frames could be read: {video_path}")
            return frame
        finally:
            cap.release()

    def analyze_video(self, video_path: str) -> dict:
        """Describe the action in the middle frame of a video.

        Returns a dict clearly labelled as SmolVLM2 experimental output,
        distinct from VISTA memory/retrieval outputs.
        """
        t0 = time.time()
        try:
            self._ensure_loaded()
            frame = self._extract_middle_frame(video_path)
            result = self._generate_from_frame(
                frame,
                "What action or activity is in this frame? Reply briefly.",
                max_new_tokens=20,
            )
            latency_ms = (time.time() - t0) * 1000.0
            return {
                "provider": PROVIDER_LABEL,
                "prediction": result,
                "latency_ms": latency_ms,
                "device": self._device,
                "training_status": CHECKPOINT_RECORD["training_status"],
                "evaluation_note": CHECKPOINT_RECORD["evaluation_note"],
                "cpu_tested": CHECKPOINT_RECORD["cpu_tested"],
                "limitations": _LIMITATIONS,
            }
        except Exception as exc:  # pylint: disable=broad-except
            logger.exception("SmolVLM2 analyze_video failed")
            return {
                "provider": PROVIDER_LABEL,
                "error": str(exc),
                "latency_ms": (time.time() - t0) * 1000.0,
                "device": self._device,
                "training_status": CHECKPOINT_RECORD["training_status"],
                "evaluation_note": CHECKPOINT_RECORD["evaluation_note"],
                "cpu_tested": CHECKPOINT_RECORD["cpu_tested"],
                "limitations": _LIMITATIONS,
            }

    def _generate_from_frame(
        self, frame, prompt: str, max_new_tokens: int = 20
    ) -> str:
        """Run the chat template over one BGR ndarray frame and generate."""
        import cv2
        import torch

        # Convert BGR (cv2) to RGB (PIL/transformers convention)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        from PIL import Image

        image = Image.fromarray(rgb)

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image"},
                    {"type": "text", "text": prompt},
                ],
            }
        ]
        prompt_text = self._processor.apply_chat_template(
            messages, add_generation_prompt=True
        )
        inputs = self._processor(
            text=prompt_text, images=[image], return_tensors="pt"
        ).to(self._device)

        with torch.no_grad():
            out_ids = self._model.generate(
                **inputs, max_new_tokens=max_new_tokens, do_sample=False
            )
        # Strip the prompt tokens from the output
        generated = out_ids[0][inputs["input_ids"].shape[1]:]
        return self._processor.decode(generated, skip_special_tokens=True).strip()

    # ── Smoke test ───────────────────────────────────────────────────────────

    def run_smoke_test(self) -> dict:
        """Generate from a dummy 224x224 black frame to verify the stack."""
        t0 = time.time()
        try:
            self._ensure_loaded()
            import numpy as np

            frame = np.zeros((224, 224, 3), dtype=np.uint8)
            output = self._generate_from_frame(
                frame, "Describe this image.", max_new_tokens=5
            )
            return {
                "success": True,
                "output": output,
                "latency_ms": (time.time() - t0) * 1000.0,
                "load_time_s": self._load_time_s,
            }
        except Exception as exc:  # pylint: disable=broad-except
            return {
                "success": False,
                "error": str(exc),
                "latency_ms": (time.time() - t0) * 1000.0,
            }
