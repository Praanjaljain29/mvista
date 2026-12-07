# VISTA AI Integration — Experiments 08–12

This document describes the AI pipeline architecture integrated into the
VISTA backend, the model used at each stage, environment configuration,
and known limitations.

## Pipeline Architecture

```
video file
   │
   ▼
preprocessing.py ──── sample frames, normalise, build clips
   │
   ▼
EXP08 VistaVisualEncoder (MobileNetV4-Conv-S, 2.49M params)
   256×256 ImageNet-normalised input → 32 tokens × 512d per frame
   │
   ▼
EXP09 VistaTemporalEncoder (2-layer causal TCN, 3.82M params)
   5-frame clip → 4 event tokens × 512d
   │
   ▼
EXP10 sequential video processing + persistent memory
   observations, temporal segments, heuristic change points
   │
   ▼
EXP11 BLIPCaptionProvider (blip-image-captioning-base)
   keyframe captions
   │
   ▼
EXP11 QwenLanguageProvider (Qwen2.5-0.5B-Instruct)
   segment descriptions and video summaries
   │
   ▼
EXP12 HybridRetrievalProvider
   MiniLM-L6-v2 384d dense embeddings + SQLite FTS5 + RRF (k=60),
   always scoped to a single video_id
   │
   ▼
VideoQAService — evidence-grounded QA; abstains when no evidence
```

## Model Specifications per Experiment

| Experiment | Component | Model / Architecture | Parameters |
|---|---|---|---|
| EXP08 | Visual encoder | `VistaVisualEncoder` (MobileNetV4-Conv-S backbone) | 2.49M |
| EXP09 | Temporal encoder | `VistaTemporalEncoder` (2-layer causal TCN) | 3.82M |
| EXP10 | Memory extraction | One-pass observation/segment/change-point pipeline | — |
| EXP11 | Captions | `Salesforce/blip-image-captioning-base` | 247M |
| EXP11 | Descriptions / summaries | `Qwen/Qwen2.5-0.5B-Instruct` | 0.5B |
| EXP12 | Retrieval embeddings | `sentence-transformers/all-MiniLM-L6-v2` | 22M |

Details:

- **EXP08** consumes 256×256 ImageNet-normalised frames and emits
  32 tokens × 512 dimensions per frame.
- **EXP09** compresses a 5-frame clip (5 × 32 × 512) into 4 event
  tokens × 512 dimensions via a 2-layer causal temporal convolution
  network.
- **EXP12** fuses dense MiniLM cosine retrieval with SQLite FTS5
  lexical search using Reciprocal Rank Fusion (k = 60). Retrieval is
  always filtered by `video_id`; cross-video results are never mixed.
- **VideoQAService** grounds every answer in retrieved evidence. When
  no evidence exists for the video, it abstains with a fixed reply
  instead of hallucinating.

## Environment Setup

Copy `backend/.env.example` to `backend/.env` and adjust:

| Variable | Default | Purpose |
|---|---|---|
| `VISTA_MODELS_DIR` | `./exp_8-12` | Directory containing the research checkpoints |
| `EXP08_CHECKPOINT` | `vista_cpu_visual_encoder_exp08.pt` | EXP08 visual encoder weights |
| `EXP09_CHECKPOINT` | `vista_exp09_temporal_encoder.pt` | EXP09 temporal encoder weights |
| `BLIP_MODEL_ID` | `Salesforce/blip-image-captioning-base` | Captioning model |
| `QWEN_MODEL_ID` | `Qwen/Qwen2.5-0.5B-Instruct` | Summary/description model |
| `MINILM_MODEL_ID` | `sentence-transformers/all-MiniLM-L6-v2` | Retrieval embedding model |
| `INFERENCE_DEVICE` | `cpu` | Torch device for all inference |
| `INFERENCE_THREADS` | `4` | Torch intra-op threads |

Models are downloaded from HuggingFace on first use of each provider
(not at application startup).

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/videos/{id}/ai-process` | Run the EXP08→EXP12 pipeline for one video |
| GET | `/api/videos/{id}/ai-status` | Pipeline progress/state for one video |
| POST | `/api/research/import` | Import an EXP10/11/12 research archive ZIP |

## Known Limitations

- EXP09 temporal-order accuracy measured at 50%, which is random
  chance — the temporal encoder is not validated for order reasoning.
- EXP12 QA has no ground-truth benchmark; abstention is the only
  quality guard.
- BLIP captions are generated from keyframes only, not every frame.
- Qwen summaries are built from captions, not raw video.
- All reference benchmarks were measured on a 4-thread Kaggle CPU
  instance; this machine's numbers have not been measured
  (see `cpu-benchmarks.md`).

For the optional experimental SmolVLM2 provider, see
`smolvlm2-experiment.md`.
