"""Tests for the EXP08 visual encoder (VISTAVisualEncoder)."""

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CHECKPOINT = REPO_ROOT / "exp_8-12" / "vista_cpu_visual_encoder_exp08.pt"


def test_load_missing_checkpoint_raises():
    from app.ai.visual_encoder import load_visual_encoder

    with pytest.raises(FileNotFoundError):
        load_visual_encoder("Z:/nonexistent/vista_cpu_visual_encoder_exp08.pt")


@pytest.mark.skipif(
    not CHECKPOINT.exists(),
    reason="EXP08 checkpoint not present in exp_8-12/",
)
def test_encoder_output_shape():
    import torch

    from app.ai.visual_encoder import (
        get_preprocessing_transform,
        load_visual_encoder,
    )

    model = load_visual_encoder(CHECKPOINT, device="cpu")
    transform = get_preprocessing_transform(256)

    from PIL import Image

    dummy = Image.new("RGB", (256, 256), color=(128, 128, 128))
    tensor = transform(dummy).unsqueeze(0)  # (1, 3, 256, 256)

    out = model.encode_frame(tensor)
    assert isinstance(out, torch.Tensor)
    assert out.shape == torch.Size([1, 32, 512])
