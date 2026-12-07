# VISTA v2 — Database Schema

All tables live in a single SQLite database (`data/vista.db`). Every connection enables `PRAGMA foreign_keys = ON`. Alembic manages all migrations.

---

## Application Tables

### `users`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| username | TEXT | NOT NULL, UNIQUE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_users_username` (UNIQUE)

---

### `workspaces`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| name | TEXT | NOT NULL |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

---

### `sessions`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| workspace_id | INTEGER | FK → workspaces.id ON DELETE CASCADE |
| title | TEXT | NOT NULL |
| description | TEXT | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |
| updated_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_sessions_workspace_id`

---

### `videos`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| session_id | INTEGER | FK → sessions.id ON DELETE CASCADE |
| original_filename | TEXT | NOT NULL |
| storage_path | TEXT | NOT NULL |
| size_bytes | INTEGER | NULLABLE |
| duration | REAL | NULLABLE (seconds) |
| width | INTEGER | NULLABLE |
| height | INTEGER | NULLABLE |
| fps | REAL | NULLABLE |
| codec | TEXT | NULLABLE |
| has_audio | BOOLEAN | NOT NULL, DEFAULT FALSE |
| container_format | TEXT | NULLABLE |
| upload_status | TEXT | NOT NULL, DEFAULT 'pending' |
| thumbnail_path | TEXT | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_videos_session_id`, `ix_videos_upload_status`

**upload_status values:** `pending`, `uploading`, `processing`, `ready`, `failed`

---

### `processing_jobs`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| job_type | TEXT | NOT NULL |
| status | TEXT | NOT NULL, DEFAULT 'queued' |
| progress | REAL | NOT NULL, DEFAULT 0.0 |
| error_message | TEXT | NULLABLE |
| started_at | DATETIME | NULLABLE |
| completed_at | DATETIME | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_processing_jobs_video_id`, `ix_processing_jobs_status`

**status values:** `queued`, `running`, `completed`, `failed`, `cancelled`

**job_type values:** `upload_validation`, `metadata_extraction`, `thumbnail_generation`, `preview_generation`

---

### `conversations`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| session_id | INTEGER | FK → sessions.id ON DELETE CASCADE |
| title | TEXT | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |
| updated_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_conversations_session_id`

---

### `messages`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| conversation_id | INTEGER | FK → conversations.id ON DELETE CASCADE |
| role | TEXT | NOT NULL |
| content | TEXT | NOT NULL |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_messages_conversation_id`

**role values:** `user`, `assistant`, `system`

---

## Future Memory Tables

These tables hold records that future AI modules will populate. The platform provides full CRUD and query infrastructure; no AI inference runs in the current phase. When no memory records exist, the frontend shows a meaningful empty state.

---

### `frames`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| timestamp | REAL | NOT NULL (seconds) |
| thumbnail_path | TEXT | NULLABLE |
| source_reference | TEXT | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_frames_video_id`, `ix_frames_timestamp`

---

### `observations`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| frame_id | INTEGER | FK → frames.id ON DELETE SET NULL, NULLABLE |
| timestamp | REAL | NOT NULL (seconds) |
| description | TEXT | NOT NULL |
| source_type | TEXT | NOT NULL |
| confidence | REAL | NULLABLE (0.0–1.0) |
| status | TEXT | NOT NULL, DEFAULT 'active' |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_observations_video_id`, `ix_observations_frame_id`

---

### `clips`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| start_time | REAL | NOT NULL (seconds) |
| end_time | REAL | NOT NULL (seconds) |
| description | TEXT | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_clips_video_id`

---

### `events`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| clip_id | INTEGER | FK → clips.id ON DELETE SET NULL, NULLABLE |
| start_time | REAL | NOT NULL (seconds) |
| end_time | REAL | NOT NULL (seconds) |
| description | TEXT | NOT NULL |
| confidence | REAL | NULLABLE (0.0–1.0) |
| status | TEXT | NOT NULL, DEFAULT 'candidate' |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_events_video_id`, `ix_events_clip_id`

---

### `entities`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| entity_type | TEXT | NOT NULL |
| display_name | TEXT | NOT NULL |
| description | TEXT | NULLABLE |
| status | TEXT | NOT NULL, DEFAULT 'active' |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_entities_video_id`, `ix_entities_entity_type`

---

### `entity_observations`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| entity_id | INTEGER | FK → entities.id ON DELETE CASCADE |
| observation_id | INTEGER | FK → observations.id ON DELETE CASCADE |
| relationship_type | TEXT | NOT NULL |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_entity_observations_entity_id`, `ix_entity_observations_observation_id`

---

### `relationships`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| source_id | INTEGER | NOT NULL |
| target_id | INTEGER | NOT NULL |
| relationship_type | TEXT | NOT NULL |
| confidence | REAL | NULLABLE (0.0–1.0) |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_relationships_video_id`, `ix_relationships_source_id`, `ix_relationships_target_id`

---

### `evidence`

| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT |
| video_id | INTEGER | FK → videos.id ON DELETE CASCADE |
| source_type | TEXT | NOT NULL |
| source_id | INTEGER | NOT NULL |
| timestamp | REAL | NULLABLE (seconds) |
| file_reference | TEXT | NULLABLE |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

**Indexes:** `ix_evidence_video_id`, `ix_evidence_source_type`

---

## Table Summary

| # | Table | Category |
|---|---|---|
| 1 | users | Application |
| 2 | workspaces | Application |
| 3 | sessions | Application |
| 4 | videos | Application |
| 5 | processing_jobs | Application |
| 6 | conversations | Application |
| 7 | messages | Application |
| 8 | frames | Memory |
| 9 | observations | Memory |
| 10 | clips | Memory |
| 11 | events | Memory |
| 12 | entities | Memory |
| 13 | entity_observations | Memory |
| 14 | relationships | Memory |
| 15 | evidence | Memory |
