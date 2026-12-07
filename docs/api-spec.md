# VISTA v2 — REST API Specification

Base URL: `http://localhost:8000`

All request and response bodies use `application/json` unless noted. File uploads use `multipart/form-data`.

---

## Sessions

### `POST /api/sessions`

Create a new session.

**Request body:**
```json
{
  "title": "string (required)",
  "description": "string (optional)",
  "workspace_id": "integer (optional, defaults to default workspace)"
}
```

**Response `201`:**
```json
{
  "id": 1,
  "workspace_id": 1,
  "title": "My Session",
  "description": null,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

### `GET /api/sessions`

List all sessions, most recently updated first.

**Query params:** `limit` (int, default 50), `offset` (int, default 0)

**Response `200`:** Array of session objects (same schema as POST response).

---

### `GET /api/sessions/{session_id}`

Get a single session.

**Response `200`:** Session object. **`404`** if not found.

---

### `PATCH /api/sessions/{session_id}`

Update session title or description.

**Request body:**
```json
{
  "title": "string (optional)",
  "description": "string (optional)"
}
```

**Response `200`:** Updated session object.

---

### `DELETE /api/sessions/{session_id}`

Delete session and all associated data (videos, jobs, conversations, memory records).

**Response `204`** No content.

---

## Videos

### `POST /api/sessions/{session_id}/videos`

Upload a video file. Triggers background processing pipeline.

**Request:** `multipart/form-data` with field `file` (video file).

**Response `201`:**
```json
{
  "id": 1,
  "session_id": 1,
  "original_filename": "clip.mp4",
  "storage_path": "videos/abc123.mp4",
  "size_bytes": 10485760,
  "duration": null,
  "width": null,
  "height": null,
  "fps": null,
  "codec": null,
  "has_audio": false,
  "container_format": null,
  "upload_status": "processing",
  "thumbnail_path": null,
  "created_at": "2024-01-01T00:00:00"
}
```

**`400`** if file type is disallowed. **`413`** if file exceeds `MAX_UPLOAD_SIZE_MB`.

---

### `GET /api/sessions/{session_id}/videos`

List all videos for a session.

**Response `200`:** Array of video objects.

---

### `GET /api/videos/{video_id}`

Get a single video record.

**Response `200`:** Video object. **`404`** if not found.

---

### `DELETE /api/videos/{video_id}`

Delete a video and all associated jobs and memory records.

**Response `204`** No content.

---

## Processing Jobs

### `GET /api/videos/{video_id}/jobs`

List all processing jobs for a video.

**Response `200`:**
```json
[
  {
    "id": 1,
    "video_id": 1,
    "job_type": "metadata_extraction",
    "status": "completed",
    "progress": 100.0,
    "error_message": null,
    "started_at": "2024-01-01T00:00:01",
    "completed_at": "2024-01-01T00:00:03",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

---

### `GET /api/jobs/{job_id}`

Get a single job record.

**Response `200`:** Job object. **`404`** if not found.

---

### `POST /api/jobs/{job_id}/cancel`

Request cancellation of a queued or running job.

**Response `200`:** Updated job object with `status: "cancelled"`.

---

## Conversations

### `POST /api/sessions/{session_id}/conversations`

Create a new conversation in a session.

**Request body:**
```json
{ "title": "string (optional)" }
```

**Response `201`:**
```json
{
  "id": 1,
  "session_id": 1,
  "title": null,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

### `GET /api/sessions/{session_id}/conversations`

List all conversations for a session.

**Response `200`:** Array of conversation objects.

---

### `GET /api/conversations/{conversation_id}/messages`

List all messages in a conversation.

**Response `200`:**
```json
[
  {
    "id": 1,
    "conversation_id": 1,
    "role": "user",
    "content": "What happens at 2:30?",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

---

### `POST /api/conversations/{conversation_id}/messages`

Add a message and receive a stub response from the not-yet-configured AI provider.

**Request body:**
```json
{ "content": "string (required)" }
```

**Response `200`:** Array of two message objects — the user message and the assistant reply.

The assistant reply content will always be:
> "AI provider not configured. VISTA is running in platform-only mode. No video understanding or reasoning is available yet."

---

### `DELETE /api/conversations/{conversation_id}`

Delete a conversation and all its messages.

**Response `204`** No content.

---

## Memory — Frames

### `GET /api/videos/{video_id}/frames`

List frames for a video.

**Query params:** `limit`, `offset`, `min_timestamp`, `max_timestamp`

**Response `200`:** Array of frame objects.

---

### `POST /api/videos/{video_id}/frames`

Create a frame record manually.

**Request body:** `{ "timestamp": float, "thumbnail_path": string|null, "source_reference": string|null }`

**Response `201`:** Frame object.

---

### `GET /api/frames/{frame_id}`

**Response `200`:** Frame object. **`404`** if not found.

---

### `DELETE /api/frames/{frame_id}`

**Response `204`** No content.

---

## Memory — Observations

### `GET /api/videos/{video_id}/observations`

**Query params:** `limit`, `offset`, `status`

**Response `200`:** Array of observation objects.

---

### `POST /api/videos/{video_id}/observations`

**Request body:** `{ "frame_id": int|null, "timestamp": float, "description": string, "source_type": string, "confidence": float|null }`

**Response `201`:** Observation object.

---

### `GET /api/observations/{observation_id}` — **`200`** or **`404`**

### `PATCH /api/observations/{observation_id}` — Update description or status. **`200`**

### `DELETE /api/observations/{observation_id}` — **`204`**

---

## Memory — Clips

### `GET /api/videos/{video_id}/clips` — **`200`** array

### `POST /api/videos/{video_id}/clips`

**Request body:** `{ "start_time": float, "end_time": float, "description": string|null }`

**Response `201`:** Clip object.

### `GET /api/clips/{clip_id}` — **`200`** or **`404`**

### `PATCH /api/clips/{clip_id}` — **`200`**

### `DELETE /api/clips/{clip_id}` — **`204`**

---

## Memory — Events

### `GET /api/videos/{video_id}/events` — **`200`** array

### `POST /api/videos/{video_id}/events`

**Request body:** `{ "clip_id": int|null, "start_time": float, "end_time": float, "description": string, "confidence": float|null, "status": string }`

**Response `201`:** Event object.

### `GET /api/events/{event_id}` — **`200`** or **`404`**

### `PATCH /api/events/{event_id}` — **`200`**

### `DELETE /api/events/{event_id}` — **`204`**

---

## Memory — Entities

### `GET /api/videos/{video_id}/entities` — **`200`** array

### `POST /api/videos/{video_id}/entities`

**Request body:** `{ "entity_type": string, "display_name": string, "description": string|null }`

**Response `201`:** Entity object.

### `GET /api/entities/{entity_id}` — **`200`** or **`404`**

### `PATCH /api/entities/{entity_id}` — **`200`**

### `DELETE /api/entities/{entity_id}` — **`204`**

---

## Memory — Entity Observations

### `GET /api/entities/{entity_id}/observations` — **`200`** array of entity_observation objects

### `POST /api/entities/{entity_id}/observations`

**Request body:** `{ "observation_id": int, "relationship_type": string }`

**Response `201`:** Entity observation object.

### `DELETE /api/entity_observations/{id}` — **`204`**

---

## Memory — Relationships

### `GET /api/videos/{video_id}/relationships` — **`200`** array

### `POST /api/videos/{video_id}/relationships`

**Request body:** `{ "source_id": int, "target_id": int, "relationship_type": string, "confidence": float|null }`

**Response `201`:** Relationship object.

### `DELETE /api/relationships/{relationship_id}` — **`204`**

---

## Memory — Evidence

### `GET /api/videos/{video_id}/evidence` — **`200`** array

### `POST /api/videos/{video_id}/evidence`

**Request body:** `{ "source_type": string, "source_id": int, "timestamp": float|null, "file_reference": string|null }`

**Response `201`:** Evidence object.

### `DELETE /api/evidence/{evidence_id}` — **`204`**

---

## Providers

### `GET /api/providers/status`

Returns the configuration status of all AI provider slots.

**Response `200`:**
```json
{
  "video_understanding": "NOT_CONFIGURED",
  "memory_engine": "NOT_CONFIGURED",
  "agent_intelligence": "NOT_CONFIGURED"
}
```

---

## System

### `GET /api/system/health`

**Response `200`:**
```json
{
  "status": "ok",
  "database": "ok",
  "filesystem": "ok",
  "ffmpeg": "ok | not_found"
}
```

---

### `GET /api/system/stats`

Dashboard aggregate counts.

**Response `200`:**
```json
{
  "total_sessions": 0,
  "total_videos": 0,
  "total_processing_jobs": 0,
  "storage_bytes_used": 0,
  "recent_sessions": []
}
```

---

## Static Files

### `GET /static/thumbnails/{filename}`

Serve thumbnail images. Served by FastAPI `StaticFiles` mount.

### `GET /static/previews/{filename}`

Serve preview clip files.

### `GET /static/videos/{filename}`

Serve original video files for in-browser playback (supports range requests).
