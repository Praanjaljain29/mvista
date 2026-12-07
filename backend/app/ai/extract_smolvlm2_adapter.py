"""Extract the SmolVLM2 LoRA adapter from the UCF101 partial experiment ZIP.

Manual helper — run once before enabling the experimental provider:

    python backend/app/ai/extract_smolvlm2_adapter.py

Extracts every entry under 'lora_adapter/' from
exp_8-12/VISTA_UCF101_Partial_Experiment.zip into
exp_8-12/smolvlm2_lora/, verifies the adapter weights size against the
expected value, and is idempotent (safe to re-run).
"""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

logger = logging.getLogger(__name__)

# Repo layout: this file lives at backend/app/ai/, repo root is three
# levels up. All paths stay relative to the repo root — nothing is
# hard-coded to a specific machine.
REPO_ROOT = Path(__file__).resolve().parents[3]

ARCHIVE_PATH = REPO_ROOT / "exp_8-12" / "VISTA_UCF101_Partial_Experiment.zip"
OUTPUT_DIR = REPO_ROOT / "exp_8-12" / "smolvlm2_lora"
PREFIX = "lora_adapter/"

# Verified size of adapter_model.safetensors inside the archive.
EXPECTED_SAFETENSORS_BYTES = 5_500_656


def extract_adapter(
    archive_path: Path = ARCHIVE_PATH,
    output_dir: Path = OUTPUT_DIR,
) -> Path:
    """Extract 'lora_adapter/' members into output_dir and verify sizes.

    Idempotent: existing files are overwritten with the archive contents.
    """
    if not archive_path.exists():
        raise FileNotFoundError(
            f"Experiment archive not found: {archive_path}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(archive_path, "r") as zf:
        members = [n for n in zf.namelist() if n.startswith(PREFIX)]
        if not members:
            raise ValueError(
                f"No 'lora_adapter/' entries found inside {archive_path}"
            )
        for name in members:
            # Flatten: lora_adapter/xyz -> smolvlm2_lora/xyz
            relative = name[len(PREFIX):]
            if not relative:
                continue  # directory entry
            dest = output_dir / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(name) as src, open(dest, "wb") as dst:
                dst.write(src.read())

    weights = output_dir / "adapter_model.safetensors"
    if weights.exists():
        actual = weights.stat().st_size
        if actual != EXPECTED_SAFETENSORS_BYTES:
            print(
                f"WARNING: adapter_model.safetensors is {actual} bytes, "
                f"expected {EXPECTED_SAFETENSORS_BYTES} — the adapter may "
                "be corrupt or a different revision."
            )
        else:
            print(
                f"adapter_model.safetensors size OK: {actual} bytes"
            )
    else:
        print("WARNING: adapter_model.safetensors was not extracted")

    print(f"Extracted LoRA adapter to {output_dir}")
    return output_dir


if __name__ == "__main__":
    extract_adapter()
