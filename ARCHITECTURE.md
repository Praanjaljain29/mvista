# VISTA v2 — Architecture Overview

## Component Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                   Browser / Next.js 14                          │
│                                                                 │
│    Dashboard  │  Sessions  │  Workspace  │  Memory  │ Settings  │
│                                                                 │
│    src/lib/api.ts  ──  typed fetch wrapper                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                     HTTP / REST (JSON)
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI  (port 8000)                       │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                      Routers                             │  │
│  │  /api/sessions  /api/videos  /api/jobs                   │  │
│  │  /api/conversations  /api/memory/*                       │  │
│  │  /api/providers  /api/system                             │  │
│  └──────────────────────────┬───────────────────────────────┘  │
│                              │  Depends(get_db)                 │
│  ┌───────────────────────────▼──────────────────────────────┐  │
│  │                      Services                            │  │
│  │  SessionService  VideoService  FFmpegService             │  │
│  │  JobService  MemoryService  ConversationService          │  │
│  └──────────┬──────────────────────────┬────────────────────┘  │
│             │                          │                        │
│             ▼                          ▼                        │
│  ┌────────────────────┐   ┌──────────────────────────────────┐ │
│  │  SQLAlchemy ORM    │   │       Provider Interfaces        │ │
│  │  + Alembic         │   │  VideoUnderstandingProvider      │ │
│  └────────┬───────────┘   │  MemoryEngineProvider            │ │
│           │               │  AgentIntelligenceProvider       │ │
│           ▼               │  (all → NOT_CONFIGURED stubs)    │ │
│  ┌────────────────────┐   └──────────────────────────────────┘ │
│  │  SQLite            │                                        │
│  │  data/vista.db     │   ┌──────────────────────────────────┐ │
│  └────────────────────┘   │  Filesystem  (./data/)           │ │
│                           │  videos/ thumbnails/ previews/   │ │
│  ┌────────────────────┐   │  exports/  logs/                 │ │
│  │  FFmpeg / ffprobe  │   └──────────────────────────────────┘ │
│  │  (subprocess)      │                                        │
│  └────────────────────┘                                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Descriptions

### Browser / Next.js 14 Frontend

The frontend is a TypeScript application built with Next.js 14 App Router and styled with Tailwind CSS. Pages are server and client components under `src/app/`. Shared UI primitives live in `src/components/`. All network calls go through `src/lib/api.ts`, which wraps the browser `fetch` API with typed request and response interfaces matching every backend schema. The dark theme palette is defined in `tailwind.config.ts`.

### FastAPI Routers

Routers are thin HTTP handlers. They parse incoming requests, validate path and query parameters, call the appropriate service, and return a typed Pydantic response. No business logic lives in routers.

### Services

Services contain all business logic and are injected into routers via FastAPI `Depends()`. They receive a SQLAlchemy session via `Depends(get_db)` and interact with the database exclusively through ORM models. `FFmpegService` runs `ffprobe` and `ffmpeg` subprocesses (never with `shell=True`) to extract media metadata and generate thumbnails.

### Provider Interfaces

`app/providers/` defines abstract base classes for the three future AI integration points: `VideoUnderstandingProvider`, `MemoryEngineProvider`, and `AgentIntelligenceProvider`. In this phase every slot is filled by a `NotConfiguredProvider` that returns status `NOT_CONFIGURED` and a fixed explanatory message. Registering a real provider requires only replacing the stub — no changes to routers or services.

### SQLAlchemy ORM + SQLite

All 15 database tables are defined as SQLAlchemy models inheriting from a shared `Base`. Alembic manages migrations under `app/migrations/`. Every database connection runs `PRAGMA foreign_keys = ON` to enforce relational integrity. The database file lives at `data/vista.db` and is git-ignored.

### Filesystem Storage

The `./data/` directory is the runtime storage root. Sub-directories hold uploaded original videos, generated thumbnails, preview clips, exports, and application logs. Paths stored in SQLite are relative to `DATA_DIR`, so the data directory can be relocated by changing one environment variable.

### FFmpeg Utilities

`FFmpegService` wraps `ffprobe` for structured media metadata extraction (duration, resolution, FPS, codec, audio stream presence, container format) and `ffmpeg` for poster thumbnail and preview clip generation. No GPU encoding flags are used. FFmpeg must be installed separately and available in PATH.
