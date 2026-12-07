# VISTA v2 — Architecture & Technical Overview

## Platform Overview

VISTA (Video Intelligence System with Temporal Analysis) v2 is a complete video intelligence platform that combines custom-trained visual and temporal encoders with state-of-the-art language models to enable natural language question-answering over video content. The platform provides a full-stack solution with a FastAPI backend, Next.js 14 frontend, and SQLite-based memory system.

---

## System Architecture

### High-Level Components

```
┌─────────────────────────────────────────────────────────────┐
│                     VISTA v2 Platform                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │  Next.js 14      │◄───────►│  FastAPI         │          │
│  │  Frontend        │  REST   │  Backend         │          │
│  │  - TypeScript    │   API   │  - Python 3.14   │          │
│  │  - Tailwind CSS  │         │  - Pydantic      │          │
│  │  - React Query   │         │  - SQLAlchemy    │          │
│  └──────────────────┘         └────────┬─────────┘          │
│                                         │                     │
│                                         ▼                     │
│                            ┌─────────────────────┐           │
│                            │  SQLite Database    │           │
│                            │  - User data        │           │
│                            │  - AI memory        │           │
│                            │  - FTS5 search      │           │
│                            └─────────────────────┘           │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │            AI Pipeline (CPU-only inference)          │   │
│  ├──────────────────────────────────────────────────────┤   │
│  │  1. Visual Encoder (EXP08)                           │   │
│  │  2. Temporal Encoder (EXP09)                         │   │
│  │  3. BLIP Captioning                                  │   │
│  │  4. Memory Extraction & Storage (EXP10/11)           │   │
│  │  5. Hybrid Retrieval & QA (EXP12)                    │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## AI Models & Components

### 1. Visual Encoder (Experiment 08)

**Purpose:** Frame-level visual feature extraction

**Architecture:**
- **Student Model:** MobileNetV4-Conv-S (pretrained on ImageNet)
- **Knowledge Distillation:** Trained using ResNet50 teacher
- **Output:** 32 visual tokens of 512 dimensions per frame
- **Input:** 256×256 RGB frames

**Model Details:**
- Parameters: 2.49 million
- Architecture: MobileNetV4 convolutional blocks → feature pooling → token projection
- Checkpoint: `vista_cpu_visual_encoder_exp08.pt` (9.74 MB)
- Training: Knowledge distillation from ResNet50 teacher on video frame dataset

**Token Format:**
```
Input:  (Batch, 3, 256, 256) RGB tensor
Output: (Batch, 32, 512) visual token tensor
```

---

### 2. Temporal Encoder (Experiment 09)

**Purpose:** Aggregate frame-level visual tokens into temporal chunks

**Architecture:**
- **Base:** Transformer encoder (4 layers, 8 attention heads)
- **Input:** Sequence of visual tokens from multiple frames
- **Output:** Chunk-level temporal representation (512-dim)
- **Chunk Size:** 10 seconds (10 frames at 1 FPS sampling)

**Model Details:**
- Parameters: 3.82 million
- Architecture: Multi-head self-attention → feed-forward → layer norm
- Checkpoint: `vista_exp09_temporal_encoder.pt` (14.9 MB)
- Training: Supervised learning on temporal action sequences

**Processing Flow:**
```
Frame tokens: (10, 32, 512) → Temporal encoder → Chunk embedding: (1, 512)
```

---

### 3. BLIP Image Captioning

**Purpose:** Generate natural language descriptions of video frames

**Model:** Salesforce/blip-image-captioning-base  
**Source:** HuggingFace Transformers  
**Size:** ~933 MB (downloaded on first run)

**Usage:**
- Selected frames are captioned to provide semantic context
- Captions stored in `observations` table with frame references
- Used for text-based retrieval alongside visual embeddings

---

### 4. Qwen Language Model

**Purpose:** Natural language understanding and question answering

**Model:** Qwen/Qwen2.5-0.5B-Instruct  
**Source:** HuggingFace Transformers  
**Size:** ~630 MB (downloaded on first run)  
**Context Length:** 4096 tokens

**Role:**
- Processes user questions
- Generates evidence-grounded answers from retrieved memory
- Formats conversational responses

---

### 5. MiniLM Sentence Embeddings

**Purpose:** Text embedding for hybrid retrieval

**Model:** sentence-transformers/all-MiniLM-L6-v2  
**Source:** HuggingFace sentence-transformers  
**Dimensions:** 384

**Usage:**
- Encode user questions into semantic vectors
- Encode stored observations and captions
- Semantic similarity search in memory database

---

### 6. SmolVLM2 (Experimental)

**Purpose:** Direct video-to-text via vision-language model (optional)

**Model:** HuggingFaceTB/SmolVLM2-256M-Video-Instruct  
**Adapter:** LoRA fine-tuned on UCF-101 subset (extracted from research experiments)  
**Configuration:** r=8, alpha=16, target_modules: q_proj, v_proj  
**Status:** Disabled by default, experimental only

**Files:**
- Base model: ~500 MB (HuggingFace)
- LoRA adapter: `exp_8-12/smolvlm2_lora/adapter_model.safetensors` (5.5 MB)

---

## AI Pipeline Architecture

### Pipeline Stages

```
Video Upload
    ↓
FFmpeg Preprocessing (1 FPS sampling)
    ↓
Visual Encoding (EXP08: frame → 32×512 tokens)
    ↓
Temporal Chunking (group frames into 10s clips)
    ↓
Temporal Encoding (EXP09: frame tokens → chunk embedding)
    ↓
Frame Captioning (BLIP: selected frames → text)
    ↓
Memory Extraction (entities, events, relationships)
    ↓
Storage (SQLite with FTS5 for text search)
```

### Memory Schema

**Seven AI Memory Tables:**

1. **ai_frames** — Sampled frames with visual tokens and embeddings
2. **ai_clips** — 10-second temporal chunks with aggregated embeddings
3. **ai_observations** — Natural language descriptions (from BLIP captions)
4. **ai_entities** — Detected objects, people, places (extracted from captions)
5. **ai_events** — Action segments with temporal bounds
6. **ai_relationships** — Entity co-occurrences and interactions
7. **ai_evidence** — Source-of-truth records linking memory to raw data

**Full-Text Search:**
- SQLite FTS5 virtual table: `ai_observations_fts`
- Tokenizer: `porter` (English stemming)
- Searchable: observation text with video context

---

## Hybrid Retrieval System (Experiment 12)

### Retrieval Strategy

**Three-stage hybrid retrieval:**

1. **Keyword Search (FTS5)**
   - Porter-stemmed full-text search over observations
   - Rank by BM25 relevance score

2. **Semantic Search (MiniLM embeddings)**
   - Cosine similarity between question and observation embeddings
   - Top-K retrieval from vector space

3. **Temporal Context (Clip references)**
   - Fetch related clips via frame references
   - Include chunk-level temporal embeddings

**Fusion:** Reciprocal rank fusion (RRF) across all three signals

---

## Dataset & Training

### Visual Encoder Dataset

**Source:** UCF-101 action recognition dataset (subset used)  
**Preprocessing:**
- Sampled frames from 101 action categories
- Resized to 256×256
- Normalized: ImageNet mean/std

**Training Method:**
- Knowledge distillation from ResNet50 teacher
- Student: MobileNetV4-Conv-S
- Loss: MSE between student and teacher feature outputs
- Goal: Lightweight encoder optimized for CPU inference

---

### Temporal Encoder Dataset

**Source:** UCF-101 temporal sequences  
**Preprocessing:**
- Frame sequences sampled at 1 FPS
- Each sequence: 10 frames (10 seconds)
- Visual tokens extracted using EXP08 encoder

**Training Method:**
- Supervised learning on action labels
- Input: sequence of frame tokens (10×32×512)
- Output: single chunk-level representation (512-dim)
- Architecture: 4-layer transformer encoder

---

### SmolVLM2 Adapter Dataset

**Source:** UCF-101 partial subset (video-caption pairs)  
**Method:** LoRA fine-tuning on base SmolVLM2-256M-Video-Instruct  
**Task:** Video question answering (VQA) on action categories  
**Configuration:**
- Rank: 8
- Alpha: 16
- Dropout: 0.0
- Target modules: q_proj, v_proj (attention query/value projections)

**Note:** Adapter is extracted from research experiments and provided as optional experimental feature only.

---

## Video Processing Pipeline

### FFmpeg Integration

**Frame Extraction:**
```bash
ffmpeg -i input.mp4 -vf fps=1 -q:v 2 frames/frame_%04d.jpg
```
- Sample rate: 1 FPS (1 frame per second)
- Format: JPEG, quality level 2

**Thumbnail Generation:**
```bash
ffmpeg -i input.mp4 -ss 00:00:01 -vframes 1 -q:v 2 thumbnail.jpg
```
- Extract single frame at 1-second mark

**Preview Clip (Optional):**
```bash
ffmpeg -i input.mp4 -t 10 -c:v libx264 -c:a aac preview.mp4
```
- First 10 seconds of video

---

## Database Schema

### Core Tables

**sessions** — Workspace/project containers  
**videos** — Video metadata and processing status  
**processing_jobs** — Async job tracking for AI pipeline  
**conversations** — QA conversation threads  
**messages** — User questions and AI responses

### AI Memory Tables

**ai_frames** — Frame-level visual tokens  
**ai_clips** — Chunk-level temporal embeddings  
**ai_observations** — Natural language frame descriptions  
**ai_entities** — Extracted objects/people/places  
**ai_events** — Detected action segments  
**ai_relationships** — Entity interactions  
**ai_evidence** — Memory-to-source linkage

**Migration:** Alembic-based schema versioning

---

## Question Answering Flow

```
User Question
    ↓
Text Embedding (MiniLM: 384-dim)
    ↓
Hybrid Retrieval:
  ├─ FTS5 keyword search (observations_fts)
  ├─ Semantic similarity (MiniLM embeddings)
  └─ Temporal context (clip references)
    ↓
Reciprocal Rank Fusion (combine top results)
    ↓
Context Assembly:
  - Retrieved observations (BLIP captions)
  - Frame timestamps
  - Clip context
    ↓
Qwen Language Model (prompt: question + context)
    ↓
Evidence-Grounded Answer
```

---

## Inference Configuration

**Device:** CPU-only (no GPU required)  
**Threads:** 4 (configurable via `INFERENCE_THREADS`)  
**PyTorch:** 2.15.0+cpu (CPU-optimized build)

**Model Loading:**
- Lazy initialization (models load on first use)
- Checkpoint validation on startup
- Graceful degradation if models missing

**Provider Status:**
- `CONFIGURED` — Model checkpoint found and loadable
- `NOT_CONFIGURED` — Checkpoint missing or path incorrect
- `ERROR` — Model load failed

---

## API Endpoints

### Video Management
- `POST /api/sessions/` — Create workspace
- `POST /api/sessions/{id}/videos` — Upload video
- `GET /api/videos/{id}` — Get video details
- `POST /api/videos/{id}/ai-process` — Trigger AI pipeline
- `GET /api/videos/{id}/ai-status` — Check processing status

### Conversational QA
- `GET /api/sessions/{id}/conversations` — List conversations
- `POST /api/sessions/{id}/conversations` — Start conversation
- `POST /api/conversations/{id}/messages` — Ask question
- `GET /api/conversations/{id}/evidence` — Get supporting evidence

### Memory Access
- `GET /api/memory/frames` — Query frame-level memory
- `GET /api/memory/clips` — Query chunk-level memory
- `GET /api/memory/observations` — Query text observations
- `GET /api/memory/entities` — Query detected entities
- `GET /api/memory/events` — Query action events

### System
- `GET /api/system/health` — Health check
- `GET /api/system/stats` — Platform statistics
- `GET /api/providers/status` — AI model status

---

## Deployment Architecture

### Backend (FastAPI)
- **Framework:** FastAPI 0.115.0
- **ASGI Server:** Uvicorn
- **Database:** SQLAlchemy ORM with SQLite
- **Dependencies:** PyTorch, Transformers, Pillow, FFmpeg
- **Environment:** Python 3.14, CPU-only

### Frontend (Next.js 14)
- **Framework:** Next.js 14.2.0 (App Router)
- **Language:** TypeScript 5.5
- **Styling:** Tailwind CSS 3.4
- **State:** React Query for API state
- **UI Components:** Lucide icons, custom components

### Storage
- **Database:** SQLite (single-file, embedded)
- **Static Files:** Local filesystem
  - Videos: `data/videos/`
  - Frames: `data/frames/`
  - Thumbnails: `data/thumbnails/`

---

## Checkpoints & Artifacts

### Required Files

**Custom Model Checkpoints:**
```
exp_8-12/
├── vista_cpu_visual_encoder_exp08.pt        (9.74 MB)
├── vista_exp09_temporal_encoder.pt          (14.9 MB)
└── smolvlm2_lora/                           (optional)
    ├── adapter_config.json
    └── adapter_model.safetensors            (5.5 MB)
```

**HuggingFace Models (auto-downloaded):**
- Salesforce/blip-image-captioning-base (~933 MB)
- Qwen/Qwen2.5-0.5B-Instruct (~630 MB)
- sentence-transformers/all-MiniLM-L6-v2 (~90 MB)
- HuggingFaceTB/SmolVLM2-256M-Video-Instruct (~500 MB, optional)

---

## Configuration

### Environment Variables (.env)

```ini
# Database
DATABASE_URL=sqlite:///./data/vista.db
DATA_DIR=./data

# Models
VISTA_MODELS_DIR=../exp_8-12
EXP08_CHECKPOINT=vista_cpu_visual_encoder_exp08.pt
EXP09_CHECKPOINT=vista_exp09_temporal_encoder.pt

# HuggingFace Model IDs
BLIP_MODEL_ID=Salesforce/blip-image-captioning-base
QWEN_MODEL_ID=Qwen/Qwen2.5-0.5B-Instruct
MINILM_MODEL_ID=sentence-transformers/all-MiniLM-L6-v2

# Inference
INFERENCE_DEVICE=cpu
INFERENCE_THREADS=4

# Optional: SmolVLM2
SMOLVLM2_ENABLED=false
SMOLVLM2_ADAPTER_PATH=
SMOLVLM2_BASE_MODEL_ID=HuggingFaceTB/SmolVLM2-256M-Video-Instruct

# Media Processing
FFMPEG_PATH=ffmpeg
FFPROBE_PATH=ffprobe
MAX_UPLOAD_SIZE_MB=2048
ALLOWED_VIDEO_EXTENSIONS=mp4,mov,mkv,avi,webm

# Server
CORS_ORIGINS=http://localhost:3000
```

---

## Key Design Decisions

### 1. CPU-Only Inference
All models optimized for CPU execution to maximize accessibility. No GPU required.

### 2. Lazy Model Loading
Models load on first use, not at startup. Checkpoint absence returns `NOT_CONFIGURED` status without crashing.

### 3. Modular Provider Architecture
AI components registered as providers with status checking. Easy to swap or disable individual models.

### 4. Hybrid Retrieval
Combines keyword (FTS5), semantic (embeddings), and temporal signals for robust QA.

### 5. Evidence Grounding
Every AI response tracks source frames/clips via `ai_evidence` table for transparency.

### 6. 1 FPS Sampling
Trade-off between accuracy and performance. Sufficient for most action understanding tasks.

### 7. 10-Second Temporal Chunks
Balances context window and granularity for action segments.

---

## Technology Stack Summary

**Backend:**
- Python 3.14
- FastAPI 0.115.0
- SQLAlchemy 2.0
- Alembic (migrations)
- PyTorch 2.15.0+cpu
- Transformers 4.44.0
- Sentence-Transformers 3.0.0
- Pillow 11.0.0

**Frontend:**
- Next.js 14.2.0
- React 18
- TypeScript 5.5
- Tailwind CSS 3.4
- React Query (TanStack Query)

**Media:**
- FFmpeg 9.1 (frame extraction, thumbnails)

**Database:**
- SQLite 3 with FTS5

---

## Performance Characteristics

**Visual Encoding:** ~50ms per frame (CPU, 256×256)  
**Temporal Encoding:** ~100ms per 10-frame chunk  
**BLIP Captioning:** ~200ms per frame  
**Memory Extraction:** ~50ms per observation  
**Hybrid Retrieval:** ~300ms per query (10 results)  
**QA Generation:** ~1-2s per question (Qwen inference)

**Typical Video:** 60-second clip at 1 FPS  
→ 60 frames → 6 chunks → ~20 seconds total AI processing

---

## Future Extensibility

The platform architecture supports:
- GPU acceleration (change `INFERENCE_DEVICE=cuda`)
- Alternative visual encoders (via provider swap)
- Multiple language models (registry pattern)
- Real-time streaming (async job system in place)
- Multi-modal fusion (audio, text overlays)
- Distributed processing (job queue already abstracted)

---

**VISTA v2** — Built for video understanding, designed for accessibility, optimized for research and production deployment.
