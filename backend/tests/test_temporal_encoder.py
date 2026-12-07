import pytest
from pathlib import Path

CHECKPOINT = Path("exp_8-12/vista_exp09_temporal_encoder.pt")

def test_load_raises_on_missing_path():
    from app.ai.temporal_encoder import load_temporal_encoder
    with pytest.raises((FileNotFoundError, Exception)):
        load_temporal_encoder("nonexistent_path.pt")

@pytest.mark.skipif(not CHECKPOINT.exists(), reason="EXP09 checkpoint not available")
def test_output_shape():
    import torch
    from app.ai.temporal_encoder import load_temporal_encoder
    model = load_temporal_encoder(str(CHECKPOINT))
    dummy = torch.randn(1, 5, 32, 512)
    with torch.no_grad():
        out = model.encode_clip(dummy)
    assert out.shape[1:] == (4, 512)
