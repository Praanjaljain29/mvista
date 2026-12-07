"use client";
import { useState } from "react";
import type {
  SessionResponse,
  VideoResponse,
  AIStatusResponse,
} from "@/lib/types";
import StatusBadge from "@/components/shared/StatusBadge";
import UploadDropzone from "@/components/shared/UploadDropzone";
import Button from "@/components/shared/Button";
import { ChevronDown, ChevronUp } from "lucide-react";

interface LeftPanelProps {
  session: SessionResponse;
  videos: VideoResponse[];
  activeVideoId: number | null;
  aiStatuses: Record<number, AIStatusResponse>;
  onSelectVideo: (video: VideoResponse) => void;
  onUpload: (file: File) => void;
}

function formatDuration(secs: number | null): string {
  if (secs === null) return "—";
  const m = Math.floor(secs / 60);
  const s = Math.floor(secs % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function LeftPanel({
  session,
  videos,
  activeVideoId,
  aiStatuses,
  onSelectVideo,
  onUpload,
}: LeftPanelProps) {
  const [showUpload, setShowUpload] = useState(false);

  return (
    <div className="flex flex-col h-full p-4 gap-4">
      {/* Session info */}
      <div className="border-b border-border pb-3">
        <h2 className="font-semibold text-text-primary truncate">
          {session.title}
        </h2>
        {session.description && (
          <p className="text-xs text-text-secondary mt-1">
            {session.description}
          </p>
        )}
      </div>

      {/* Video list */}
      <div className="flex-1 overflow-y-auto space-y-2">
        <p className="text-xs font-medium text-text-secondary uppercase tracking-wide">
          Videos ({videos.length})
        </p>
        {videos.length === 0 ? (
          <p className="text-xs text-text-secondary">
            No videos yet. Upload one below.
          </p>
        ) : (
          videos.map((v) => (
            <div
              key={v.id}
              className={`rounded-md border p-2 cursor-pointer transition-colors ${
                activeVideoId === v.id
                  ? "border-accent bg-accent/10"
                  : "border-border hover:border-accent/40"
              }`}
              onClick={() => onSelectVideo(v)}
            >
              <p className="text-xs font-medium text-text-primary truncate">
                {v.original_filename}
              </p>
              <div className="mt-1 flex items-center justify-between">
                <div className="flex items-center gap-1.5">
                  <span className="text-xs text-text-secondary">
                    {formatDuration(v.duration)}
                  </span>
                  {aiStatuses[v.id]?.embeddings_indexed ? (
                    <span
                      className="inline-block h-2 w-2 rounded-full bg-green-500"
                      title="AI Memory Ready"
                    />
                  ) : aiStatuses[v.id]?.visual_encoded ? (
                    <span
                      className="inline-block h-2 w-2 rounded-full bg-yellow-500"
                      title="AI Processing"
                    />
                  ) : null}
                </div>
                <StatusBadge status={v.upload_status} />
              </div>
              {aiStatuses[v.id]?.embeddings_indexed && (
                <a
                  href={`/memory?video_id=${v.id}`}
                  onClick={(e) => e.stopPropagation()}
                  className="mt-1.5 block text-center text-xs text-indigo-400 hover:text-indigo-300 hover:underline"
                >
                  View Memory →
                </a>
              )}
            </div>
          ))
        )}
      </div>

      {/* Upload section */}
      <div className="border-t border-border pt-3">
        <Button
          variant="secondary"
          size="sm"
          className="w-full mb-2"
          onClick={() => setShowUpload((p) => !p)}
        >
          {showUpload ? (
            <>
              <ChevronUp size={14} className="mr-1" /> Hide Upload
            </>
          ) : (
            <>
              <ChevronDown size={14} className="mr-1" /> Upload Video
            </>
          )}
        </Button>
        {showUpload && (
          <UploadDropzone
            onFile={(file) => {
              onUpload(file);
              setShowUpload(false);
            }}
          />
        )}
      </div>
    </div>
  );
}
