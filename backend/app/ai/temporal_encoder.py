"""
VISTA Temporal Encoder — Experiment 09

Two-layer causal Temporal Convolutional Network that maps a 5-frame visual
feature clip to 4 temporal event tokens.

Architecture (derived from checkpoint state dict):
  - position_embedding: Parameter(1, 5, 512)
  - event_queries: Parameter(1, 4, 512)
  - input_norm: LayerNorm(512)
  - blocks: ModuleList of 2 × CausalTCNBlock
      each block: conv1 (512,512,k=3 causal) + norm1 + conv2 (512,512,k=3 causal) + norm2
  - key_projection: Linear(512,512)   — checkpoint compat, not used in forward
  - classifier: Sequential[LayerNorm(512), Linear(512→13)]  — compat only
  - future_predictor: Linear(512,512)  — compat only
  - order_classifier: Sequential[LayerNorm(512), Linear(512→256), ReLU, Dropout, Linear(256→1)]

Forward output: (B, 4, 512) — 4 temporal event tokens.
"""

from __future__ import annotations

import os
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F


class CausalTCNBlock(nn.Module):
    """Single causal TCN residual block with two depth-wise convolutions."""

    def __init__(self, channels: int = 512, kernel_size: int = 3) -> None:
        super().__init__()
        self.kernel_size = kernel_size
        self.pad_len = kernel_size - 1  # causal left-padding

        self.conv1 = nn.Conv1d(channels, channels, kernel_size=kernel_size, padding=0)
        self.conv2 = nn.Conv1d(channels, channels, kernel_size=kernel_size, padding=0)
        self.norm1 = nn.LayerNorm(channels)
        self.norm2 = nn.LayerNorm(channels)

    def _causal_conv(self, conv: nn.Conv1d, x: torch.Tensor) -> torch.Tensor:
        """Apply conv with left-only (causal) padding to preserve time length."""
        # x: (B, C, T)
        x = F.pad(x, (self.pad_len, 0))  # pad left, no future leakage
        return conv(x)  # (B, C, T)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (B, C, T) time-series tensor.

        Returns:
            (B, C, T) — same shape.
        """
        # Branch 1: conv1 → norm1 (norm operates on last dim, transpose accordingly)
        h = self._causal_conv(self.conv1, x)       # (B, C, T)
        h = h.transpose(1, 2)                       # (B, T, C) for LayerNorm
        h = self.norm1(h)
        h = h.transpose(1, 2)                       # (B, C, T)

        # Branch 2: conv2 → norm2
        h = self._causal_conv(self.conv2, h)        # (B, C, T)
        h = h.transpose(1, 2)
        h = self.norm2(h)
        h = h.transpose(1, 2)                       # (B, C, T)

        return h


class VISTATemporalEncoder(nn.Module):
    """Two-layer causal TCN temporal encoder from VISTA Exp 09."""

    def __init__(self) -> None:
        super().__init__()

        self.position_embedding = nn.Parameter(torch.zeros(1, 5, 512))
        self.event_queries = nn.Parameter(torch.zeros(1, 4, 512))

        self.input_norm = nn.LayerNorm(512)

        self.blocks = nn.ModuleList([
            CausalTCNBlock(512, kernel_size=3),
            CausalTCNBlock(512, kernel_size=3),
        ])

        # Checkpoint-compatibility heads — not used in forward
        self.key_projection = nn.Linear(512, 512, bias=False)

        # classifier.0 = LayerNorm, classifier.1 = Linear(512→13)
        self.classifier = nn.Sequential(
            nn.LayerNorm(512),
            nn.Linear(512, 13),
        )

        self.future_predictor = nn.Linear(512, 512)

        # order_classifier indices: 0=LayerNorm, 1=Linear(512→256), 2=ReLU,
        # 3=Dropout, 4=Linear(256→1)
        self.order_classifier = nn.Sequential(
            nn.LayerNorm(512),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(),
            nn.Linear(256, 1),
        )

    def forward(self, frame_tokens: torch.Tensor) -> torch.Tensor:
        """
        Args:
            frame_tokens: (B, 5, 32, 512) visual tokens for 5 consecutive frames.

        Returns:
            event_tokens: (B, 4, 512) temporal event token tensor.
        """
        # Mean-pool 32 visual tokens per frame → (B, 5, 512)
        x = frame_tokens.mean(dim=2)

        # Add positional embedding and normalise
        x = x + self.position_embedding       # (B, 5, 512)
        x = self.input_norm(x)                 # (B, 5, 512)

        # TCN blocks operate on (B, C, T)
        x = x.transpose(1, 2)                  # (B, 512, 5)
        for block in self.blocks:
            x = block(x)                       # (B, 512, 5)
        x = x.transpose(1, 2)                  # (B, 5, 512)

        # Produce 4 event tokens: skip frame-0, add event queries
        # (frames 1-4 carry temporal context; event_queries serve as learned pivots)
        event_tokens = x[:, 1:, :] + self.event_queries   # (B, 4, 512)

        return event_tokens  # (B, 4, 512)

    def encode_clip(self, frame_tokens: torch.Tensor) -> torch.Tensor:
        """Encode a single 5-frame clip.

        Args:
            frame_tokens: (1, 5, 32, 512) visual tokens.

        Returns:
            (1, 4, 512) temporal event tokens.
        """
        with torch.no_grad():
            return self.forward(frame_tokens)


def load_temporal_encoder(
    checkpoint_path: str | os.PathLike,
    device: str = "cpu",
) -> VISTATemporalEncoder:
    """Load VISTATemporalEncoder from an Exp 09 checkpoint.

    Args:
        checkpoint_path: Path to ``vista_exp09_temporal_encoder.pt``.
        device: Torch device string (default ``'cpu'``).

    Returns:
        Loaded model in eval mode.

    Raises:
        FileNotFoundError: If the checkpoint file does not exist.
    """
    path = Path(checkpoint_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Temporal encoder checkpoint not found: {path.resolve()}"
        )

    ckpt = torch.load(str(path), map_location=device, weights_only=False)
    state_dict = ckpt["model_state_dict"]

    model = VISTATemporalEncoder()
    model.load_state_dict(state_dict, strict=True)
    model.to(device)
    model.eval()
    return model


if __name__ == "__main__":
    import sys

    here = Path(__file__).parent
    ckpt_path = (
        here / ".." / ".." / ".." / "exp_8-12" / "vista_exp09_temporal_encoder.pt"
    )

    model = load_temporal_encoder(ckpt_path, device="cpu")

    # Dummy input: batch=1, 5 frames, 32 tokens per frame, 512 dims
    dummy = torch.zeros(1, 5, 32, 512)
    out = model.encode_clip(dummy)
    print(f"Output shape: {out.shape}")
    assert out.shape == torch.Size([1, 4, 512]), f"Expected (1,4,512), got {out.shape}"
    print("temporal_encoder OK")
    sys.exit(0)
