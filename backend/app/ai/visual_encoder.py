"""
VISTA Visual Encoder — Experiment 08

MobileNetV4-Conv-S student distilled from NVIDIA C-RADIO.

Architecture (derived from checkpoint state dict):
  - backbone: mobilenetv4_conv_small.e1200_r224_in1k (features_only, out_indices=[3]) → 96ch
  - spatial_projection: Conv2d(96, 512, 1) + BN(512)
  - token_norm: LayerNorm(512)
  - token_mixer: Linear(512,512) + ReLU + Linear(512,512)  (indices 0 and 2)
  - position_embedding: Parameter(1, 32, 512)
  - teacher_head: Linear(512, 1152)  — checkpoint compat only
  - object_head: Linear(512, 80)     — checkpoint compat only

Forward output: (B, 32, 512) — 32 spatial tokens, 512 dims each.
"""

from __future__ import annotations

import os
from pathlib import Path

import timm
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms


class VISTAVisualEncoder(nn.Module):
    """MobileNetV4-Conv-S student visual encoder from VISTA Exp 08."""

    def __init__(self, backbone_channels: int = 96) -> None:
        super().__init__()

        # Positional embedding over 32 spatial tokens
        self.position_embedding = nn.Parameter(torch.zeros(1, 32, 512))

        # MobileNetV4-Conv-S backbone — features_only, extract stage-3 (96ch)
        self.backbone = timm.create_model(
            "mobilenetv4_conv_small.e1200_r224_in1k",
            pretrained=False,
            features_only=True,
            out_indices=[3],
        )

        # Spatial projection: 96ch → 512ch (Conv2d + BN)
        self.spatial_projection = nn.Sequential(
            nn.Conv2d(backbone_channels, 512, kernel_size=1, bias=False),
            nn.BatchNorm2d(512),
        )

        # Token-level LayerNorm
        self.token_norm = nn.LayerNorm(512)

        # Token mixer: Linear → ReLU → Linear  (checkpoint indices 0 and 2)
        self.token_mixer = nn.Sequential(
            nn.Linear(512, 512),
            nn.ReLU(),
            nn.Linear(512, 512),
        )

        # Auxiliary heads — stored for checkpoint compatibility, not used in forward
        self.teacher_head = nn.Linear(512, 1152)
        self.object_head = nn.Linear(512, 80)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (B, 3, H, W) normalised RGB image tensor.

        Returns:
            tokens: (B, 32, 512) visual token tensor.
        """
        # Extract stage-3 features: list[(B, 96, h, w)]
        features = self.backbone(x)
        feat = features[0]  # (B, 96, h, w)

        # Project to 512 channels
        feat = self.spatial_projection(feat)  # (B, 512, h, w)

        # Reshape to fixed 4×8 token grid = 32 tokens
        feat = F.adaptive_avg_pool2d(feat, (4, 8))  # (B, 512, 4, 8)
        B = feat.shape[0]
        tokens = feat.permute(0, 2, 3, 1).reshape(B, 32, 512)  # (B, 32, 512)

        # Normalise, mix, add positional embedding
        tokens = self.token_norm(tokens)
        tokens = self.token_mixer(tokens)
        tokens = tokens + self.position_embedding

        return tokens  # (B, 32, 512)

    def encode_frame(self, image_tensor: torch.Tensor) -> torch.Tensor:
        """Encode a single pre-processed frame.

        Args:
            image_tensor: (1, 3, H, W) or (3, H, W) pre-processed tensor.

        Returns:
            (1, 32, 512) token tensor.
        """
        if image_tensor.dim() == 3:
            image_tensor = image_tensor.unsqueeze(0)
        with torch.no_grad():
            return self.forward(image_tensor)

    def encode_frames_batch(self, tensors: torch.Tensor) -> torch.Tensor:
        """Encode a batch of pre-processed frames.

        Args:
            tensors: (B, 3, H, W) pre-processed tensor batch.

        Returns:
            (B, 32, 512) token tensor.
        """
        with torch.no_grad():
            return self.forward(tensors)


def load_visual_encoder(
    checkpoint_path: str | os.PathLike,
    device: str = "cpu",
) -> VISTAVisualEncoder:
    """Load VISTAVisualEncoder from an Exp 08 checkpoint.

    Args:
        checkpoint_path: Path to ``vista_cpu_visual_encoder_exp08.pt``.
        device: Torch device string (default ``'cpu'``).

    Returns:
        Loaded model in eval mode.

    Raises:
        FileNotFoundError: If the checkpoint file does not exist.
    """
    path = Path(checkpoint_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Visual encoder checkpoint not found: {path.resolve()}"
        )

    ckpt = torch.load(str(path), map_location=device, weights_only=False)
    state_dict = ckpt["model_state_dict"]

    # Determine backbone output channels from the spatial_projection conv weight
    backbone_channels: int = state_dict["spatial_projection.0.weight"].shape[1]

    model = VISTAVisualEncoder(backbone_channels=backbone_channels)

    missing, unexpected = model.load_state_dict(state_dict, strict=True)  # noqa: F841
    # strict=True raises if there are any mismatches; the variables are assigned
    # only to satisfy linters — runtime errors surface automatically.

    model.to(device)
    model.eval()
    return model


def get_preprocessing_transform(image_size: int = 256) -> transforms.Compose:
    """Return the standard preprocessing pipeline used during Exp 08 training."""
    return transforms.Compose(
        [
            transforms.Resize(image_size),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ]
    )


if __name__ == "__main__":
    import sys

    # Resolve checkpoint relative to this file: ../../exp_8-12/
    here = Path(__file__).parent
    ckpt_path = here / ".." / ".." / ".." / "exp_8-12" / "vista_cpu_visual_encoder_exp08.pt"

    model = load_visual_encoder(ckpt_path, device="cpu")

    transform = get_preprocessing_transform(256)
    dummy_pil = __import__("PIL.Image", fromlist=["Image"]).new("RGB", (256, 256), color=(128, 128, 128))
    dummy_tensor = transform(dummy_pil).unsqueeze(0)  # (1, 3, 256, 256)

    out = model.encode_frame(dummy_tensor)
    print(f"Output shape: {out.shape}")
    assert out.shape == torch.Size([1, 32, 512]), f"Expected (1,32,512), got {out.shape}"
    print("visual_encoder OK")
    sys.exit(0)
