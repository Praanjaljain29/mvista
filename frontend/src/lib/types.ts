// All API response and request shape interfaces for VISTA v2

export interface SessionResponse {
  id: number;
  workspace_id: number | null;
  title: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface SessionCreate {
  title: string;
  description?: string | null;
}

export interface SessionUpdate {
  title?: string | null;
  description?: string | null;
}

export interface SessionListResponse {
  items: SessionResponse[];
  total: number;
}

export interface VideoResponse {
  id: number;
  session_id: number;
  original_filename: string;
  storage_path: string;
  size_bytes: number;
  duration: number | null;
  width: number | null;
  height: number | null;
  fps: number | null;
  codec: string | null;
  has_audio: boolean;
  container_format: string | null;
  upload_status: string;
  created_at: string;
}

export interface VideoUploadResponse {
  id: number;
  session_id: number;
  original_filename: string;
  upload_status: string;
  created_at: string;
}

export interface VideoListResponse {
  items: VideoResponse[];
  total: number;
}

export interface ProcessingJobResponse {
  id: number;
  video_id: number;
  job_type: string;
  status: string;
  progress: number;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
}

export interface ProcessingJobListResponse {
  items: ProcessingJobResponse[];
  total: number;
}

export interface ConversationResponse {
  id: number;
  session_id: number;
  title: string | null;
  created_at: string;
  updated_at: string;
}

export interface ConversationListResponse {
  items: ConversationResponse[];
  total: number;
}

export interface MessageResponse {
  id: number;
  conversation_id: number;
  role: string;
  content: string;
  created_at: string;
}

export interface MessageCreate {
  role: string;
  content: string;
}

export interface MessageListResponse {
  items: MessageResponse[];
  total: number;
}

export interface FrameResponse {
  id: number;
  video_id: number;
  timestamp: number;
  thumbnail_path: string | null;
  source_reference: string | null;
}

export interface ObservationResponse {
  id: number;
  video_id: number;
  frame_id: number | null;
  timestamp: number | null;
  description: string | null;
  source_type: string | null;
  confidence: number | null;
  status: string;
}

export interface ClipResponse {
  id: number;
  video_id: number;
  start_time: number;
  end_time: number;
  description: string | null;
}

export interface EventResponse {
  id: number;
  video_id: number;
  clip_id: number | null;
  start_time: number;
  end_time: number;
  description: string | null;
  confidence: number | null;
  status: string;
}

export interface EntityResponse {
  id: number;
  video_id: number;
  entity_type: string;
  display_name: string;
  description: string | null;
  status: string;
}

export interface RelationshipResponse {
  id: number;
  video_id: number;
  source_id: number;
  target_id: number;
  relationship_type: string;
  confidence: number | null;
}

export interface EvidenceResponse {
  id: number;
  video_id: number;
  source_type: string;
  source_id: number | null;
  timestamp: number | null;
  file_reference: string | null;
}

export interface HealthResponse {
  status: string;
  version: string;
}

export interface ProviderInfo {
  name: string;
  status: string;
  description: string;
}

export interface ProviderStatusResponse {
  providers: ProviderInfo[];
}

export interface StatsResponse {
  session_count: number;
  video_count: number;
  job_count: number;
  storage_bytes_used: number;
  recent_sessions: SessionResponse[];
}
