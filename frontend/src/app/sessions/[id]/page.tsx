"use client";
import { useState, useEffect, useRef, useCallback } from "react";
import { useParams } from "next/navigation";
import {
  getSession,
  getVideosForSession,
  createConversation,
  listConversations,
  getMessages,
  uploadVideo,
  getJobsForVideo,
  getVideoAIStatus,
  triggerAIPipeline,
} from "@/lib/api";
import type {
  SessionResponse,
  VideoResponse,
  ConversationResponse,
  MessageResponse,
  AIStatusResponse,
} from "@/lib/types";
import WorkspaceLayout from "@/components/workspace/WorkspaceLayout";
import LeftPanel from "@/components/workspace/LeftPanel";
import CenterPanel from "@/components/workspace/CenterPanel";
import ChatPanel from "@/components/workspace/ChatPanel";

export default function WorkspacePage() {
  const params = useParams();
  const sessionId = Number(params.id);

  const [session, setSession] = useState<SessionResponse | null>(null);
  const [videos, setVideos] = useState<VideoResponse[]>([]);
  const [activeVideo, setActiveVideo] = useState<VideoResponse | null>(null);
  const [selectedVideoId, setSelectedVideoId] = useState<number | null>(null);
  const [conversation, setConversation] =
    useState<ConversationResponse | null>(null);
  const [messages, setMessages] = useState<MessageResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [aiStatuses, setAIStatuses] = useState<
    Record<number, AIStatusResponse>
  >({});

  const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const aiPollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(
    null
  );
  const videosRef = useRef<VideoResponse[]>([]);
  videosRef.current = videos;

  const refreshAIStatuses = useCallback(async () => {
    const current = videosRef.current;
    if (current.length === 0) return;
    const updates: Record<number, AIStatusResponse> = {};
    await Promise.all(
      current.map(async (v) => {
        try {
          updates[v.id] = await getVideoAIStatus(v.id);
        } catch {
          // backend offline or status unavailable
        }
      })
    );
    if (Object.keys(updates).length > 0) {
      setAIStatuses((prev) => ({ ...prev, ...updates }));
    }
  }, []);

  const fetchVideos = useCallback(async () => {
    try {
      const data = await getVideosForSession(sessionId);
      setVideos(data.items);
    } catch {
      // ignore
    }
  }, [sessionId]);

  useEffect(() => {
    async function init() {
      try {
        const [sess, convsData, videosData] = await Promise.all([
          getSession(sessionId),
          listConversations(sessionId),
          getVideosForSession(sessionId).catch(() => ({ items: [], total: 0 })),
        ]);
        setSession(sess);
        setVideos(videosData.items);

        // Load or create a conversation
        let conv = convsData.items[0] ?? null;
        if (!conv) {
          conv = await createConversation(sessionId, "Default");
        }
        setConversation(conv);

        const msgData = await getMessages(conv.id);
        setMessages(msgData.items);

        // Initial AI status fetch
        await refreshAIStatuses();
      } catch {
        // backend offline
      } finally {
        setLoading(false);
      }
    }
    init();

    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
      }
      if (aiPollIntervalRef.current) {
        clearInterval(aiPollIntervalRef.current);
      }
    };
  }, [sessionId, refreshAIStatuses]);

  // Poll AI status every 5 seconds until all videos are fully indexed
  useEffect(() => {
    if (videos.length === 0) return;

    const allDone = videos.every(
      (v) => aiStatuses[v.id]?.embeddings_indexed === true
    );
    if (allDone) {
      if (aiPollIntervalRef.current) {
        clearInterval(aiPollIntervalRef.current);
        aiPollIntervalRef.current = null;
      }
      return;
    }

    if (aiPollIntervalRef.current) return;

    aiPollIntervalRef.current = setInterval(async () => {
      const current = videosRef.current;
      if (current.length === 0) return;
      const allIndexed = current.every(
        (v) => aiStatuses[v.id]?.embeddings_indexed === true
      );
      if (allIndexed) {
        if (aiPollIntervalRef.current) {
          clearInterval(aiPollIntervalRef.current);
          aiPollIntervalRef.current = null;
        }
        return;
      }
      await refreshAIStatuses();
    }, 5000);

    return () => {
      if (aiPollIntervalRef.current) {
        clearInterval(aiPollIntervalRef.current);
        aiPollIntervalRef.current = null;
      }
    };
  }, [videos, aiStatuses, refreshAIStatuses]);

  async function handleUpload(file: File) {
    if (!session) return;
    try {
      const uploaded = await uploadVideo(session.id, file);
      // Add optimistic entry
      const optimistic: VideoResponse = {
        id: uploaded.id,
        session_id: uploaded.session_id,
        original_filename: uploaded.original_filename,
        storage_path: "",
        size_bytes: file.size,
        duration: null,
        width: null,
        height: null,
        fps: null,
        codec: null,
        has_audio: false,
        container_format: null,
        upload_status: uploaded.upload_status,
        created_at: uploaded.created_at,
      };
      setVideos((prev) => [...prev, optimistic]);

      // Start AI processing automatically once media processing finishes
      setTimeout(() => {
        triggerAIPipeline(uploaded.id).catch(() => {
          // AI pipeline trigger is best-effort
        });
      }, 3000);

      // Poll until all jobs complete
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
      }
      pollIntervalRef.current = setInterval(async () => {
        try {
          const jobsData = await getJobsForVideo(uploaded.id);
          const allDone = jobsData.items.every(
            (j) => j.status === "completed" || j.status === "failed"
          );
          if (allDone || jobsData.items.length === 0) {
            if (pollIntervalRef.current) {
              clearInterval(pollIntervalRef.current);
              pollIntervalRef.current = null;
            }
            // Refresh video list
            await fetchVideos();
            // Kick off the AI pipeline for this video
            try {
              await triggerAIPipeline(uploaded.id);
            } catch {
              // best-effort
            }
          }
        } catch {
          if (pollIntervalRef.current) {
            clearInterval(pollIntervalRef.current);
            pollIntervalRef.current = null;
          }
        }
      }, 2000);
    } catch {
      // upload failed
    }
  }

  function handleSelectVideo(v: VideoResponse) {
    setActiveVideo(v);
    setSelectedVideoId(v.id);
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full p-6">
        <p className="text-sm text-text-secondary">Loading workspace…</p>
      </div>
    );
  }

  if (!session) {
    return (
      <div className="flex items-center justify-center h-full p-6">
        <p className="text-sm text-text-secondary">Session not found.</p>
      </div>
    );
  }

  return (
    <WorkspaceLayout
      left={
        <LeftPanel
          session={session}
          videos={videos}
          activeVideoId={activeVideo?.id ?? null}
          aiStatuses={aiStatuses}
          onSelectVideo={handleSelectVideo}
          onUpload={handleUpload}
        />
      }
      center={<CenterPanel video={activeVideo} />}
      right={
        <ChatPanel
          conversation={conversation}
          messages={messages}
          videoId={selectedVideoId}
          aiStatus={
            selectedVideoId !== null
              ? aiStatuses[selectedVideoId] ?? null
              : null
          }
        />
      }
    />
  );
}
