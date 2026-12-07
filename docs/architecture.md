# VISTA v2 — System Architecture

## Overview

VISTA v2 is a video memory and understanding platform built for local, CPU-only deployment. The current phase delivers the full software platform — sessions, video management, media processing, memory schema, and conversation infrastructure — without AI inference. Future AI modules will slot into defined provider interfaces without touching the core platform.

---

## Component Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                        Browser / Client                              │
│                                                                      │
│   ┌──────────────────────────────────────────────────────────────┐  │
│   │                     Next.js 14 Frontend                      │  │
│   │  App Router • TypeScript • Tailwind CSS                      │  │
│   │                                                              │  │
│   │  Pages: Dashboard | Sessions | Workspace | Memory | Settings │  │
│   │  Components: SessionCard | VideoPlayer | ChatPanel | ...     │  │
│   │  API Client: src/lib/api.ts (typed fetch wrapper)            │  │
│   └────────────────────────────┬─────────────────────────────────┘  │
└────────────────────────────────│────────────────────────────────────┘
                                 │  HTTP / REST (JSON)
                                 ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        FastAPI Backend                               │
│                                                                      │
│   ┌─────────────┐  ┌──────────────┐  ┌──────────────────────────┐  │
│   │   Routers   │  │   Services   │  │   Background Tasks       │  │
│   │  (thin HTTP │→ │ (business    │→ │  (upload validation,     │  │
│   │   handlers) │  │  logic)      │  │   metadata extraction,   │  │
│   └─────────────┘  └──────┬───────┘  │   thumbnail generation)  │  │
│                            │          └──────────────────────────┘  │
│               ┌────────────┴────────────┐                           │
│               ▼                         ▼                           │
│   ┌───────────────────┐    ┌────────────────────────┐              │
│   │  SQLAlchemy ORM   │    │   Provider Interfaces  │              │
│   │  (models + Base)  │    │  VideoUnderstanding    │              │
│   └────────┬──────────┘    │  MemoryEngine          │              │
│            │               │  AgentIntelligence     │              │
│            ▼               └────────────────────────┘              │
│   ┌───────────────────┐                                             │
│   │  SQLite Database  │                                             │
│   │  (Alembic mgr)    │                                             │
│   └───────────────────┘                                             │
│                                                                      │
│   ┌───────────────────────────────────────────────────────────────┐ │
│   │               Local Filesystem  (./data/)                     │ │
│   │   videos/   thumbnails/   previews/   exports/   logs/        │ │
│   └───────────────────────────────────────────────────────────────┘ │
│                                                                      │
│   ┌───────────────────────────────────────────────────────────────┐ │
│   │               FFmpeg / ffprobe utilities                      │ │
│   │   Metadata extraction • Thumbnail generation • Preview clips  │ │
│   └───────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Layer Descriptions

### Next.js 14 Frontend

The frontend is a TypeScript single-page application using the App Router. All pages are under `src/app/`. Shared UI lives in `src/components/`. Network calls go through `src/lib/api.ts`, which wraps `fetch` with typed request and response interfaces. The dark theme is defined in `tailwind.config.ts` using an extended palette.

### FastAPI Backend

Routers in `app/routers/` handle HTTP concerns only: parsing requests, calling the appropriate service, and returning responses. Services in `app/services/` hold all business logic and are injected via `Depends()`. All DB access goes through SQLAlchemy sessions, obtained via `Depends(get_db)`.

### SQLAlchemy ORM + SQLite

All database models inherit from `app.database.Base`. SQLite is the single source of truth. Alembic manages migrations under `app/migrations/`. Every connection enables `PRAGMA foreign_keys = ON`.

### Provider Interfaces

`app/providers/` contains abstract base classes for future AI modules:
- `VideoUnderstandingProvider` — frame analysis and caption generation
- `MemoryEngineProvider` — observation and entity storage
- `AgentIntelligenceProvider` — natural-language query answering

Each provider ships with a `NotConfiguredProvider` stub that returns a clear status rather than raising an error. All provider statuses are `NOT_CONFIGURED` until an implementation is registered.

### Filesystem Storage

The `./data/` directory is git-ignored. Sub-directories hold uploaded videos, generated thumbnails, preview clips, exports, and application logs. Paths stored in SQLite are relative to `DATA_DIR`, making the data directory relocatable.

### FFmpeg Utilities

`app/services/ffmpeg_service.py` wraps `ffprobe` for metadata extraction and `ffmpeg` for thumbnail and preview generation. No GPU flags are used. All subprocesses are launched without `shell=True`.

### Background Task Manager

Upload processing runs through FastAPI `BackgroundTasks`. Each job creates a `processing_jobs` row that tracks status (`queued → running → completed | failed | cancelled`), progress percentage, and error messages. This row is the durable record of every media processing operation.
