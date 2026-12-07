import type {
  SessionResponse,
  SessionCreate,
  SessionUpdate,
  SessionListResponse,
  VideoResponse,
  VideoUploadResponse,
  VideoListResponse,
  ProcessingJobResponse,
  ProcessingJobListResponse,
  ConversationResponse,
  ConversationListResponse,
  MessageCreate,
  MessageListResponse,
  HealthResponse,
  ProviderStatusResponse,
  StatsResponse,
  FrameResponse,
  ObservationResponse,
  ClipResponse,
  EventResponse,
  EntityResponse,
  RelationshipResponse,
  EvidenceResponse,
  AIStatusResponse,
  AIPipelineTriggerResponse,
  QAEvidenceItem,
  QAEvidenceListResponse,
} from "./types";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, options);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API error ${res.status}: ${text}`);
  }
  if (res.status === 204) {
    return undefined as unknown as T;
  }
  return res.json() as Promise<T>;
}

// Sessions
export async function createSession(
  data: SessionCreate
): Promise<SessionResponse> {
  return request<SessionResponse>("/api/sessions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function listSessions(
  skip = 0,
  limit = 20
): Promise<SessionListResponse> {
  return request<SessionListResponse>(
    `/api/sessions?skip=${skip}&limit=${limit}`
  );
}

export async function getSession(id: number): Promise<SessionResponse> {
  return request<SessionResponse>(`/api/sessions/${id}`);
}

export async function updateSession(
  id: number,
  data: SessionUpdate
): Promise<SessionResponse> {
  return request<SessionResponse>(`/api/sessions/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function deleteSession(id: number): Promise<void> {
  return request<void>(`/api/sessions/${id}`, { method: "DELETE" });
}

// Videos
export async function uploadVideo(
  sessionId: number,
  file: File
): Promise<VideoUploadResponse> {
  const form = new FormData();
  form.append("file", file);
  return request<VideoUploadResponse>(
    `/api/sessions/${sessionId}/videos`,
    { method: "POST", body: form }
  );
}

export async function getVideo(videoId: number): Promise<VideoResponse> {
  return request<VideoResponse>(`/api/videos/${videoId}`);
}

export async function deleteVideo(videoId: number): Promise<void> {
  return request<void>(`/api/videos/${videoId}`, { method: "DELETE" });
}

// Processing jobs
export async function getJob(
  jobId: number
): Promise<ProcessingJobResponse> {
  return request<ProcessingJobResponse>(`/api/jobs/${jobId}`);
}

export async function getJobsForVideo(
  videoId: number
): Promise<ProcessingJobListResponse> {
  return request<ProcessingJobListResponse>(
    `/api/videos/${videoId}/jobs`
  );
}

// Conversations
export async function createConversation(
  sessionId: number,
  title?: string | null
): Promise<ConversationResponse> {
  return request<ConversationResponse>(
    `/api/sessions/${sessionId}/conversations`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: title ?? null }),
    }
  );
}

export async function listConversations(
  sessionId: number
): Promise<ConversationListResponse> {
  return request<ConversationListResponse>(
    `/api/sessions/${sessionId}/conversations`
  );
}

export async function getConversation(
  convId: number
): Promise<ConversationResponse> {
  return request<ConversationResponse>(`/api/conversations/${convId}`);
}

export async function sendMessage(
  convId: number,
  data: MessageCreate
): Promise<MessageListResponse> {
  return request<MessageListResponse>(
    `/api/conversations/${convId}/messages`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }
  );
}

export async function getMessages(
  convId: number
): Promise<MessageListResponse> {
  return request<MessageListResponse>(
    `/api/conversations/${convId}/messages`
  );
}

// Memory
type MemoryEntity =
  | "frames"
  | "observations"
  | "clips"
  | "events"
  | "entities"
  | "relationships"
  | "evidence"
  | "entity-observations";

type MemoryRecord =
  | FrameResponse
  | ObservationResponse
  | ClipResponse
  | EventResponse
  | EntityResponse
  | RelationshipResponse
  | EvidenceResponse
  | Record<string, unknown>;

export async function listMemory(
  entity: MemoryEntity,
  videoId: number,
  skip = 0,
  limit = 50
): Promise<MemoryRecord[]> {
  return request<MemoryRecord[]>(
    `/api/memory/${entity}?video_id=${videoId}&skip=${skip}&limit=${limit}`
  );
}

export async function createMemoryRecord(
  entity: MemoryEntity,
  data: Record<string, unknown>
): Promise<MemoryRecord> {
  return request<MemoryRecord>(`/api/memory/${entity}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function deleteMemoryRecord(
  entity: MemoryEntity,
  id: number
): Promise<void> {
  return request<void>(`/api/memory/${entity}/${id}`, {
    method: "DELETE",
  });
}

export async function getVideosForSession(
  sessionId: number
): Promise<VideoListResponse> {
  return request<VideoListResponse>(`/api/sessions/${sessionId}/videos`);
}

// AI pipeline
export async function getVideoAIStatus(
  videoId: number
): Promise<AIStatusResponse> {
  return request<AIStatusResponse>(`/api/videos/${videoId}/ai-status`);
}

export async function triggerAIPipeline(
  videoId: number
): Promise<AIPipelineTriggerResponse> {
  return request<AIPipelineTriggerResponse>(
    `/api/videos/${videoId}/ai-process`,
    { method: "POST" }
  );
}

export async function getConversationEvidence(
  convId: number
): Promise<QAEvidenceListResponse> {
  const items = await request<QAEvidenceItem[]>(
    `/api/conversations/${convId}/evidence`
  );
  return { items, total: items.length };
}

// System
export async function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/api/system/health");
}

export async function getStats(): Promise<StatsResponse> {
  return request<StatsResponse>("/api/system/stats");
}

export async function getProviderStatus(): Promise<ProviderStatusResponse> {
  return request<ProviderStatusResponse>("/api/providers/status");
}
