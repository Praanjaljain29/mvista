# VISTA v2 — Implementation Task Checklist

Tasks are ordered by dependency. Each FEAT is independently committable.

---

## FEAT-001 · Root Scaffolding and Specification Documents

- [ ] Create directory skeleton: `docs/`, `backend/`, `frontend/`, `data/`
- [ ] `.gitignore` — Python, Node, data directories, DB files, editor noise
- [ ] `docs/architecture.md`
- [ ] `docs/database-schema.md` — all 15 tables with columns, types, FK, indexes
- [ ] `docs/api-spec.md` — all endpoints grouped by router
- [ ] `docs/implementation-tasks.md` (this file)
- [ ] `README.md` — Windows, WSL, Linux setup instructions
- [ ] `.env.example` — all 8 config keys
- [ ] `ARCHITECTURE.md` — ASCII diagram + component descriptions
- [ ] `docker-compose.yml` — backend + frontend services + named volume

---

## FEAT-002 · Backend Foundation

**Files to create:**

- [ ] `backend/requirements.txt` — fastapi, uvicorn, sqlalchemy, alembic, pydantic, python-multipart, python-magic-bin, aiofiles
- [ ] `backend/app/__init__.py`
- [ ] `backend/app/main.py` — FastAPI app factory, CORS, router registration, static file mounts, startup event
- [ ] `backend/app/config.py` — Settings model reading from `.env` via pydantic-settings
- [ ] `backend/app/database.py` — SQLAlchemy engine, `Base`, `get_db` dependency, `PRAGMA foreign_keys = ON`
- [ ] `backend/app/models/__init__.py`
- [ ] `backend/app/models/application.py` — User, Workspace, Session, Video, ProcessingJob, Conversation, Message
- [ ] `backend/app/models/memory.py` — Frame, Observation, Clip, Event, Entity, EntityObservation, Relationship, Evidence
- [ ] `backend/app/schemas/__init__.py`
- [ ] `backend/app/schemas/session.py` — SessionCreate, SessionUpdate, SessionResponse
- [ ] `backend/app/schemas/video.py` — VideoResponse, VideoMetadata
- [ ] `backend/app/schemas/job.py` — ProcessingJobResponse
- [ ] `backend/app/schemas/conversation.py` — ConversationCreate, MessageCreate, MessageResponse
- [ ] `backend/app/schemas/memory.py` — Frame, Observation, Clip, Event, Entity, Relationship, Evidence schemas
- [ ] `backend/app/migrations/env.py` — Alembic env with `Base.metadata`
- [ ] `backend/alembic.ini`
- [ ] Run `alembic revision --autogenerate -m "initial_schema"` and `alembic upgrade head`

---

## FEAT-003 · Backend Routers and Services

**Services:**

- [ ] `backend/app/services/session_service.py` — CRUD for sessions and workspaces
- [ ] `backend/app/services/video_service.py` — upload handling, file storage, status updates
- [ ] `backend/app/services/ffmpeg_service.py` — metadata extraction, thumbnail generation, preview generation (subprocess, no shell=True)
- [ ] `backend/app/services/job_service.py` — job creation, status transitions, cancellation
- [ ] `backend/app/services/memory_service.py` — CRUD for all 8 memory entity types
- [ ] `backend/app/services/conversation_service.py` — conversation and message management

**Providers:**

- [ ] `backend/app/providers/__init__.py`
- [ ] `backend/app/providers/base.py` — abstract base classes: VideoUnderstandingProvider, MemoryEngineProvider, AgentIntelligenceProvider
- [ ] `backend/app/providers/not_configured.py` — stub implementations returning `NOT_CONFIGURED` status and fixed reply string

**Routers:**

- [ ] `backend/app/routers/sessions.py`
- [ ] `backend/app/routers/videos.py`
- [ ] `backend/app/routers/jobs.py`
- [ ] `backend/app/routers/conversations.py`
- [ ] `backend/app/routers/memory.py` — frames, observations, clips, events, entities, entity_observations, relationships, evidence
- [ ] `backend/app/routers/providers.py`
- [ ] `backend/app/routers/system.py` — health, stats

---

## FEAT-004 · Backend Tests

- [ ] `backend/tests/__init__.py`
- [ ] `backend/tests/conftest.py` — in-memory SQLite test DB, TestClient fixture
- [ ] `backend/tests/test_sessions.py` — create, list, get, update, delete
- [ ] `backend/tests/test_videos.py` — upload (mocked ffmpeg), metadata, delete
- [ ] `backend/tests/test_jobs.py` — job status transitions
- [ ] `backend/tests/test_conversations.py` — conversation and message CRUD, stub AI reply
- [ ] `backend/tests/test_memory.py` — CRUD for frames, observations, clips, events, entities
- [ ] `backend/tests/test_system.py` — health check, stats
- [ ] All tests pass: `cd backend && pytest tests/ -v --tb=short`

---

## FEAT-005 · Frontend Foundation

- [ ] `frontend/package.json` — next 14, react, react-dom, typescript, tailwindcss, postcss, autoprefixer
- [ ] `frontend/tsconfig.json` — strict: true, paths alias `@/*` → `src/*`
- [ ] `frontend/tailwind.config.ts` — dark theme palette (slate/zinc base + accent colors)
- [ ] `frontend/postcss.config.js`
- [ ] `frontend/next.config.js` — API proxy to `http://localhost:8000`
- [ ] `frontend/src/app/layout.tsx` — root layout, dark background, fonts
- [ ] `frontend/src/app/globals.css` — Tailwind directives
- [ ] `frontend/src/lib/api.ts` — typed fetch wrapper for all backend endpoints
- [ ] `frontend/src/lib/types.ts` — TypeScript interfaces matching all API response schemas
- [ ] `frontend/src/components/ui/` — Button, Input, Card, Badge, Modal, Spinner, EmptyState
- [ ] `frontend/src/components/layout/` — Sidebar, TopNav, PageHeader

---

## FEAT-006 · Frontend Pages

- [ ] `frontend/src/app/page.tsx` — redirect to `/dashboard`
- [ ] `frontend/src/app/dashboard/page.tsx` — stats from `GET /api/system/stats`, recent sessions
- [ ] `frontend/src/app/sessions/page.tsx` — list all sessions, create new session button
- [ ] `frontend/src/app/sessions/[id]/page.tsx` — three-panel workspace (video list, player, chat)
- [ ] `frontend/src/app/sessions/[id]/memory/page.tsx` — memory explorer tabs
- [ ] `frontend/src/app/settings/page.tsx` — provider status display
- [ ] `frontend/src/components/sessions/SessionCard.tsx`
- [ ] `frontend/src/components/sessions/CreateSessionModal.tsx`
- [ ] `frontend/src/components/video/VideoPlayer.tsx` — HTML5 video element, timestamp display
- [ ] `frontend/src/components/video/VideoUpload.tsx` — drag-and-drop + progress bar
- [ ] `frontend/src/components/video/ThumbnailStrip.tsx`
- [ ] `frontend/src/components/chat/ChatPanel.tsx` — message list + composer + NOT_CONFIGURED banner
- [ ] `frontend/src/components/memory/MemoryExplorer.tsx` — tab-based view for all 8 entity types
- [ ] Zero TypeScript errors: `cd frontend && npx tsc --noEmit`
- [ ] Zero build errors: `cd frontend && npm run build`

---

## Cross-Cutting Constraints (all FEATs)

- No `torch`, `transformers`, `numpy`, `scipy`, or CUDA imports anywhere
- No `shell=True` in any subprocess call
- No AI-generated fake data in any response
- All provider statuses return `NOT_CONFIGURED`
- Fixed chat reply string verbatim in `not_configured.py`
- `PRAGMA foreign_keys = ON` on every SQLite connection
- Pydantic v2 — `ConfigDict(from_attributes=True)` on all ORM schemas
- TypeScript `strict: true` in `tsconfig.json`
- `.gitignore` covers all data, DB, and environment files
