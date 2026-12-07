import os

# ── Force HuggingFace offline mode before any HF import ──────────────────────
# These must be set in os.environ directly — transformers and huggingface_hub
# read them at import time, before pydantic-settings loads the .env file.
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_DATASETS_OFFLINE", "1")
# Suppress the "unauthenticated requests" warning noise
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.routers import (
    conversations,
    memory,
    processing,
    providers,
    research,
    sessions,
    system,
    videos,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: initialise DB and register AI providers on startup."""
    # Init DB first so tables exist before providers try to query them
    init_db()
    # Register concrete providers; each is lazy — no weights are loaded here.
    # If checkpoints are absent the providers silently return NOT_CONFIGURED.
    try:
        from app.providers.registry import register_ai_providers
        register_ai_providers(settings)
    except Exception:
        # Provider registration must never crash the app
        pass
    yield
    # Shutdown: nothing to clean up for CPU-only lazy-loaded models


app = FastAPI(title="VISTA v2", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(sessions.router)
app.include_router(videos.router)
app.include_router(processing.router)
app.include_router(memory.router)
app.include_router(conversations.router)
app.include_router(providers.router)
app.include_router(research.router)
app.include_router(system.router)

# Static file mounts — directories are created by init_db() in the lifespan startup
try:
    app.mount(
        "/static/videos",
        StaticFiles(directory=f"{settings.data_dir}/videos"),
        name="videos",
    )
except Exception:
    pass

try:
    app.mount(
        "/static/thumbnails",
        StaticFiles(directory=f"{settings.data_dir}/thumbnails"),
        name="thumbnails",
    )
except Exception:
    pass

try:
    app.mount(
        "/static/previews",
        StaticFiles(directory=f"{settings.data_dir}/previews"),
        name="previews",
    )
except Exception:
    pass
