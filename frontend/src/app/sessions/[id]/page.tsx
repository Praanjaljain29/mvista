"use client";
import { useState, useEffect, useRef, useCallback } from "react";
import { useParams } from "next/navigation";
import {
  getSession,
  listSessions,
  createConversation,
  listConversations,
  getMessages,
  uploadVideo,
  getJobsForVideo,
} from "@/lib/api";
import type {
  SessionResponse,
  VideoResponse,
  ConversationResponse,
  MessageResponse,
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
  const [conversation, setConversation] =
    useState<ConversationResponse | null>(null);
  const [messages, setMessages] = useState<MessageResponse[]>([]);
  const [loading, setLoading] = useState(true);

  const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const fetchVideos = useCallback(async () => {
    // We fetch the full session list to get videos, using a lightweight approach
    // by re-fetching sessions list and finding our session
    try {
      const { items } = await listSessions(0, 100);
      const found = items.find((s) => s.id === sessionId);
      if (found) setSession(found);
    } catch {
      // ignore
    }
  }, [sessionId]);

  useEffect(() => {
    async function init() {
      try {
        const [sess, convsData] = await Promise.all([
          getSession(sessionId),
          listConversations(sessionId),
        ]);
        setSession(sess);

        // Load or create a conversation
        let conv = convsData.items[0] ?? null;
        if (!conv) {
          conv = await createConversation(sessionId, "Default");
        }
        setConversation(conv);

        const msgData = await getMessages(conv.id);
        setMessages(msgData.items);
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
    };
  }, [sessionId]);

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
            // Refresh session to get updated video list
            await fetchVideos();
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
          onSelectVideo={setActiveVideo}
          onUpload={handleUpload}
        />
      }
      center={<CenterPanel video={activeVideo} />}
      right={
        <ChatPanel conversation={conversation} messages={messages} />
      }
    />
  );
}
