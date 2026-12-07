# VISTA v2

**Video Intelligence and Semantic Temporal Analysis — Platform v2**

VISTA v2 is a video memory and understanding platform. This repository contains the software platform: session management, video upload and media processing, database infrastructure, memory schema, and conversational interface. AI inference modules are not included in this phase.

---

## Prerequisites

- **Python 3.11+**
- **Node.js 20+** and npm
- **FFmpeg** in PATH (required for media metadata and thumbnail generation)
- **Git**

Verify before proceeding:

```powershell
python --version      # 3.11+
node --version        # 20+
ffmpeg -version       # any recent build
```

---

## Windows (PowerShell — Native)

### 1. Clone and enter the repository

```powershell
git clone <repo-url> mvista
cd mvista
```

### 2. Configure environment

```powershell
Copy-Item .env.example .env
# Edit .env if you want to change DATA_DIR or other settings
```

### 3. Set up the Python backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements.txt

# Apply database migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Docs at `http://localhost:8000/docs`.

### 4. Set up the Next.js frontend (new terminal)

```powershell
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`.

### 5. Run backend tests

```powershell
cd backend
.venv\Scripts\Activate.ps1
pytest tests/ -v --tb=short
```

---

## WSL (Windows Subsystem for Linux)

### 1. Install prerequisites inside WSL

```bash
sudo apt update && sudo apt install -y python3.11 python3.11-venv python3-pip ffmpeg
# Install Node 20 via nvm:
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 20
```

### 2. Clone and configure

```bash
git clone <repo-url> mvista
cd mvista
cp .env.example .env
```

### 3. Backend

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend (new terminal)

```bash
cd frontend
npm install
npm run dev
```

---

## Linux / macOS

### 1. Install prerequisites

**macOS (Homebrew):**
```bash
brew install python@3.11 ffmpeg node@20
```

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install -y python3.11 python3.11-venv python3-pip ffmpeg nodejs npm
```

### 2. Clone and configure

```bash
git clone <repo-url> mvista
cd mvista
cp .env.example .env
```

### 3. Backend

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend (new terminal)

```bash
cd frontend
npm install
npm run dev
```

---

## Docker Compose

Build and run both services with a single command:

```bash
docker compose up --build
```

- API: `http://localhost:8000`
- Frontend: `http://localhost:3000`

Video data persists in the `vista_data` named volume. To reset:

```bash
docker compose down -v
```

---

## Project Structure

```
mvista/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app factory
│   │   ├── config.py         # Settings from .env
│   │   ├── database.py       # SQLAlchemy engine + get_db
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic v2 request/response schemas
│   │   ├── routers/          # HTTP route handlers (thin)
│   │   ├── services/         # Business logic
│   │   ├── providers/        # AI provider interface stubs
│   │   └── migrations/       # Alembic migration scripts
│   ├── tests/
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js App Router pages
│   │   ├── components/       # Reusable UI components
│   │   └── lib/              # API client + TypeScript types
│   ├── package.json
│   └── tsconfig.json
├── data/                     # Git-ignored runtime storage
│   ├── videos/
│   ├── thumbnails/
│   ├── previews/
│   ├── exports/
│   └── logs/
├── docs/                     # Specification documents
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
├── docker-compose.yml
└── README.md
```

---

## Configuration

All configuration is read from `.env`. See `.env.example` for the full list of keys.

| Key | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./data/vista.db` | SQLAlchemy database URL |
| `DATA_DIR` | `./data` | Root directory for all stored files |
| `MAX_UPLOAD_SIZE_MB` | `2048` | Maximum video upload size |
| `ALLOWED_VIDEO_EXTENSIONS` | `mp4,mov,mkv,avi,webm` | Accepted file extensions |
| `FFMPEG_PATH` | `ffmpeg` | Path to ffmpeg binary |
| `FFPROBE_PATH` | `ffprobe` | Path to ffprobe binary |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed CORS origins |

---

## Notes

- No GPU or CUDA dependencies are used. The platform runs entirely on CPU.
- AI provider slots (`video_understanding`, `memory_engine`, `agent_intelligence`) are present but return `NOT_CONFIGURED`. The chat interface will show a clear placeholder message.
- The `data/` directory is excluded from version control. Back it up separately if it contains important session data.
