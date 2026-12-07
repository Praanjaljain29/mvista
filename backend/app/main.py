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
    sessions,
    system,
    videos,
)

# Initialise database and data directories before anything else
init_db()

app = FastAPI(title="VISTA v2", version="2.0.0")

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
app.include_router(system.router)

# Static file mounts — directories are guaranteed to exist because init_db() ran above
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
