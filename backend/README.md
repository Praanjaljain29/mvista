# VISTA v2 Backend

Python 3.11+ / FastAPI backend.

## Prerequisites

- Python 3.11 or later
- FFmpeg in PATH (for media processing; tests mock it so it is not required for tests)

## Setup

### 1. Create a virtual environment

**Windows (PowerShell):**
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS / WSL:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

**Windows:**
```powershell
venv\Scripts\pip install -r requirements.txt
```

**Linux / macOS / WSL:**
```bash
venv/bin/pip install -r requirements.txt
```

### 3. Run database migrations

```powershell
# Windows
venv\Scripts\python -m alembic upgrade head

# Linux / macOS
venv/bin/python -m alembic upgrade head
```

This creates `data/vista.db` at the repo root.

### 4. Start the development server

```powershell
# Windows
venv\Scripts\uvicorn app.main:app --reload --port 8000

# Linux / macOS
venv/bin/uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## Running tests

```powershell
# Windows
venv\Scripts\python -m pytest tests/ -v --tb=short

# Linux / macOS
venv/bin/python -m pytest tests/ -v --tb=short
```

## Environment variables

Copy `.env.example` to `.env` and edit as needed. All variables have defaults so the
app starts without an `.env` file.

| Variable                    | Default                      | Description                    |
|-----------------------------|------------------------------|--------------------------------|
| `DATABASE_URL`              | `sqlite:///./data/vista.db`  | SQLAlchemy connection string   |
| `DATA_DIR`                  | `./data`                     | Root for uploaded files        |
| `MAX_UPLOAD_SIZE_MB`        | `2048`                       | Maximum upload size in MB      |
| `ALLOWED_VIDEO_EXTENSIONS`  | `mp4,mov,mkv,avi,webm`       | Comma-separated allowed exts   |
| `FFMPEG_PATH`               | `ffmpeg`                     | Path to ffmpeg binary          |
| `FFPROBE_PATH`              | `ffprobe`                    | Path to ffprobe binary         |
| `LOG_LEVEL`                 | `INFO`                       | Python logging level           |
| `CORS_ORIGINS`              | `http://localhost:3000`      | Allowed CORS origins           |
