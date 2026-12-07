# SmolVLM2 — Experimental / Partial LoRA

**Status: EXPERIMENTAL. Disabled by default.** This provider is an
optional comparison point only. It does **not** replace the primary
VISTA pipeline (Experiments 08–12).

## Checkpoint

| Property | Value |
|---|---|
| Base model | `HuggingFaceTB/SmolVLM2-256M-Video-Instruct` (~500 MB, downloaded from HuggingFace on first use) |
| Adapter type | LoRA |
| LoRA r / alpha / dropout | 8 / 16 / 0.05 |
| Target modules | `q_proj`, `k_proj`, `v_proj`, `o_proj` |
| Adapter size | 5.5 MB safetensors (5,500,656 bytes) |
| Checkpoints | steps 500 / 1000 / 1500 + final |
| PEFT version | 0.22.0 |
| Training status | **PARTIAL** — 1,503 steps completed, one epoch planned but NOT completed |

## Dataset Split Contamination

The training loop processed videos from all three UCF101 splits
simultaneously:

- 1,104 steps from `train/` paths
- 201 steps from `test/` paths
- 197 steps from `val/` paths

All 20 UCF101 group IDs (g01–g20) appear across all splits. The
evaluation sample (256 examples) therefore overlaps the training data.

**The 72.66% fine-tuned label-hit score is NOT a valid held-out
result. True held-out performance is unknown.**

The baseline (non-fine-tuned) label-hit score was approximately
10.55%. All numbers are preliminary, from a 256-example evaluation
sample, and not a validated benchmark.

## CPU Inference

CPU inference has **NOT been benchmarked** on this machine. No
CPU-compatibility or CPU-performance claim is made until it is
actually tested.

## How to Enable / Disable

1. Extract the LoRA adapter from the experiment archive (idempotent):

   ```
   python backend/app/ai/extract_smolvlm2_adapter.py
   ```

   This extracts `lora_adapter/*` from
   `exp_8-12/VISTA_UCF101_Partial_Experiment.zip` into
   `exp_8-12/smolvlm2_lora/` and verifies the safetensors size.

2. Set in `backend/.env`:

   ```
   SMOLVLM2_ENABLED=true
   SMOLVLM2_ADAPTER_PATH=./exp_8-12/smolvlm2_lora
   SMOLVLM2_BASE_MODEL_ID=HuggingFaceTB/SmolVLM2-256M-Video-Instruct
   ```

   The base model (~500 MB) is downloaded from HuggingFace on first
   use of the provider, never at application startup.

3. Restart the backend. The provider registers under
   `smolvlm2_experimental` (never as the default
   `video_understanding` provider).

To disable: set `SMOLVLM2_ENABLED=false` (or remove the variables) and
restart. When disabled, no SmolVLM2 code or model is loaded and the
VISTA pipeline runs exactly as before.

## Output Labelling

All outputs from this provider are labelled
`SmolVLM2 — Experimental / Partial LoRA` and remain distinguishable
from VISTA visual encoder outputs, temporal memory, captions and
summaries, and retrieval-grounded QA answers.

## Installation Note

`peft` is required for adapter loading
(`pip install -r backend/requirements.txt`). It is imported lazily;
nothing loads while the provider is disabled.
