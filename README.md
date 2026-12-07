# VISTA v2 — Video Intelligence Platform

**Video Intelligence and Semantic Temporal Analysis**

VISTA v2 is a full-stack video understanding platform that lets you upload any video and ask natural language questions about its content. It combines custom-trained visual and temporal encoders (Experiments 08–12) with BLIP captioning, Qwen language model, and hybrid retrieval — all running **100% offline on CPU**, no GPU required.

![VISTA v2](docs/vista-banner.png)

---

## What It Does

- Upload a video → AI automatically extracts visual memory frame-by-frame
- Ask questions in plain English → get evidence-grounded answers with timestamps
- All processing is local — no cloud APIs, no internet required after first setup

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python 3.11+, SQLAlchemy, SQLite |
| Visual Encoder | Custom MobileNetV4-Conv-S (EXP08, 2.49M params) |
| Temporal Encoder | Custom 4-layer Transformer (EXP09, 3.82M params) |
| Captioning | BLIP (Salesforce/blip-image-captioning-base) |
| Language Model | Qwen2.5-0.5B-Instruct |
| Retrieval | Hybrid FTS5 + semantic embeddings (MiniLM) |
| Media | FFmpeg |

---

## Prerequisites

Install these before anything else:

| Tool | Version | Download |
|---|---|---|
| Python | 3.11+ | https://www.python.org/downloads/ |
| Node.js | 20+ | https://nodejs.org/ |
| FFmpeg | Any recent | https://www.gyan.dev/ffmpeg/builds/ (Windows) / `brew install ffmpeg` (Mac) / `apt install ffmpeg` (Linux) |
| Git | Any | https://git-scm.com/ |

Verify:
```bash
python --version    # 3.11+
node --version      # 20+
ffmpeg -version     # any
git --version
```

---

## Quick Start (Windows PowerShell)

### 1. Clone the repository

```powershell
git clone https://github.com/Praanjaljain29/mvista.git
cd mvista
git checkout feature/exp08-12-integration
```

### 2. Download AI model checkpoints

The two custom checkpoints must be placed in the `exp_8-12/` folder.
If you have the files already (`.pt` files from the research experiments):

```
mvista/
└── exp_8-12/
    ├── vista_cpu_visual_encoder_exp08.pt   ← EXP08 visual encoder
    └── vista_exp09_temporal_encoder.pt     ← EXP09 temporal encoder
```

> **Note:** These checkpoints are research artifacts and not included in the repository due to file size. Contact the repository owner to obtain them.

### 3. Download HuggingFace models (one-time, then fully offline)

Run this once to cache all models locally:

```powershell
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

# Download all HuggingFace models to local cache (~1.6 GB total)
python scripts\download_models.py
```

After this step, the system runs **completely offline**. No internet connection needed.

### 4. Configure environment

```powershell
# From the backend/ directory
Copy-Item .env.example .env
```

Open `backend\.env` and set your FFmpeg path:

```ini
FFMPEG_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe
FFPROBE_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffprobe.exe
```

> On Mac/Linux just use `ffmpeg` and `ffprobe` if they are on your PATH.

### 5. Set up the database

```powershell
# Still in backend/ with venv active
alembic upgrade head
```

### 6. Run the backend

```powershell
# From backend/ directory, venv active
.\venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
```

Wait for:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 7. Run the frontend (new terminal)

```powershell
cd mvista\frontend
npm install
npm run dev
```

Wait for:
```
✓ Ready on http://localhost:3000
```

### 8. Open in browser

Go to **http://localhost:3000**

---

## Quick Start (Mac / Linux)

```bash
git clone https://github.com/Praanjaljain29/mvista.git
cd mvista
git checkout feature/exp08-12-integration

# Backend
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Download models (one-time)
python scripts/download_models.py

# Configure
cp .env.example .env
# Edit .env — set VISTA_MODELS_DIR, FFMPEG_PATH, FFPROBE_PATH

# Migrate DB
alembic upgrade head

# Start backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

New terminal:
```bash
cd mvista/frontend
npm install
npm run dev
```

---

## FFmpeg Installation

### Windows
1. Download from https://www.gyan.dev/ffmpeg/builds/ → **ffmpeg-release-essentials.zip**
2. Extract to `C:\ffmpeg\`
3. Set in `backend\.env`:
   ```ini
   FFMPEG_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe
   FFPROBE_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffprobe.exe
   ```

### Mac
```bash
brew install ffmpeg
# Leave FFMPEG_PATH=ffmpeg in .env (it's on PATH)
```

### Linux
```bash
sudo apt install ffmpeg
# Leave FFMPEG_PATH=ffmpeg in .env (it's on PATH)
```

---

## Environment Configuration

Full reference for `backend/.env`:

```ini
# ── Paths ──────────────────────────────────────────────────────
VISTA_MODELS_DIR=../exp_8-12
DATABASE_URL=sqlite:///./data/vista.db
DATA_DIR=./data

# ── FFmpeg (use full path on Windows) ──────────────────────────
FFMPEG_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe
FFPROBE_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffprobe.exe

# ── Offline mode (no downloads after first run) ─────────────────
TRANSFORMERS_OFFLINE=1
HF_HUB_OFFLINE=1
HF_DATASETS_OFFLINE=1

# ── Inference ──────────────────────────────────────────────────
INFERENCE_DEVICE=cpu
INFERENCE_THREADS=4

# ── HuggingFace Model IDs (used during first download only) ────
BLIP_MODEL_ID=Salesforce/blip-image-captioning-base
QWEN_MODEL_ID=Qwen/Qwen2.5-0.5B-Instruct
MINILM_MODEL_ID=sentence-transformers/all-MiniLM-L6-v2

# ── Optional: SmolVLM2 experimental provider ───────────────────
SMOLVLM2_ENABLED=false
SMOLVLM2_BASE_MODEL_ID=HuggingFaceTB/SmolVLM2-256M-Video-Instruct
SMOLVLM2_ADAPTER_PATH=

# ── Server ─────────────────────────────────────────────────────
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_SIZE_MB=2048
ALLOWED_VIDEO_EXTENSIONS=mp4,mov,mkv,avi,webm
LOG_LEVEL=INFO
```

---

## Project Structure

```
mvista/
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app + lifespan
│   │   ├── config.py                 # Settings from .env
│   │   ├── database.py               # SQLAlchemy engine
│   │   ├── ai/
│   │   │   ├── visual_encoder.py     # EXP08 MobileNetV4 encoder
│   │   │   ├── temporal_encoder.py   # EXP09 Transformer encoder
│   │   │   └── preprocessing.py      # Frame sampling, chunking
│   │   ├── models/                   # ORM models (12 tables)
│   │   ├── schemas/                  # Pydantic v2 schemas
│   │   ├── routers/                  # API route handlers
│   │   ├── services/
│   │   │   ├── ai_pipeline.py        # Full AI processing pipeline
│   │   │   ├── qa_service.py         # Hybrid retrieval + QA
│   │   │   ├── ffmpeg_service.py     # Media processing
│   │   │   └── research_importer.py  # EXP10-12 data import
│   │   └── providers/
│   │       ├── registry.py           # Provider registry
│   │       └── implementations/      # BLIP, Qwen, MiniLM, etc.
│   ├── migrations/                   # Alembic migrations
│   ├── scripts/
│   │   └── download_models.py        # One-time model downloader
│   ├── tests/                        # 35 passing tests
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   ├── app/                      # Next.js App Router
│   │   └── components/
│   │       └── workspace/
│   │           ├── ChatPanel.tsx     # Video-scoped QA chat
│   │           ├── EvidencePanel.tsx # Source evidence display
│   │           └── LeftPanel.tsx     # AI status indicators
│   └── package.json
├── exp_8-12/                         # Model checkpoints (not in git)
│   ├── vista_cpu_visual_encoder_exp08.pt
│   ├── vista_exp09_temporal_encoder.pt
│   └── smolvlm2_lora/                # Optional LoRA adapter
├── ARCHITECTURE.md                   # Full technical deep-dive
├── docker-compose.yml
└── README.md
```

---

## AI Models — Disk Space

| Model | Size | Source |
|---|---|---|
| EXP08 visual encoder | 9.7 MB | Local checkpoint |
| EXP09 temporal encoder | 14.9 MB | Local checkpoint |
| BLIP captioning | ~933 MB | HuggingFace cache |
| Qwen2.5-0.5B | ~630 MB | HuggingFace cache |
| MiniLM-L6-v2 | ~90 MB | HuggingFace cache |
| **Total** | **~1.7 GB** | |

HuggingFace cache location:
- Windows: `C:\Users\<you>\.cache\huggingface\hub\`
- Mac/Linux: `~/.cache/huggingface/hub/`

---

## Running Tests

```powershell
cd backend
venv\Scripts\Activate.ps1
pytest tests/ -v
```

Expected: **35 passed, 1 skipped**

---

## Docker (optional)

```bash
docker compose up --build
```

- API: http://localhost:8000
- Frontend: http://localhost:3000

---

## Troubleshooting

**Video stuck on "pending"**
→ FFmpeg path is wrong. Set the full absolute path in `backend/.env`:
```ini
FFMPEG_PATH=C:/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe
```

**"Visual encoder provider is not configured"**
→ Checkpoint not found. Check `VISTA_MODELS_DIR` in `.env` points to the folder containing the `.pt` files.

**Models trying to download despite OFFLINE=1**
→ The model was never cached. Run `python scripts/download_models.py` once with internet, then set offline flags.

**Port 8000 or 3000 already in use**
```powershell
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

**"No module named X"**
→ Venv not activated. Run `venv\Scripts\Activate.ps1` (Windows) or `source venv/bin/activate` (Mac/Linux) first.

---

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full technical deep-dive covering all models, training data, pipeline stages, and design decisions.

---

## License

Research prototype. Contact repository owner for usage rights.
