"use client";
import { useRef } from "react";
import type { VideoResponse } from "@/lib/types";
import VideoPlayer, { VideoPlayerHandle } from "./VideoPlayer";
import ThumbnailStrip from "./ThumbnailStrip";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface CenterPanelProps {
  video: VideoResponse | null;
}

export default function CenterPanel({ video }: CenterPanelProps) {
  const playerRef = useRef<VideoPlayerHandle>(null);

  if (!video) {
    return (
      <div className="flex h-full items-center justify-center">
        <p className="text-sm text-text-secondary">
          Select a video from the left panel.
        </p>
      </div>
    );
  }

  // Use the dedicated streaming endpoint — avoids Windows path issues with StaticFiles
  const videoUrl = `${BASE_URL}/api/videos/${video.id}/stream`;

  const thumbnails = Array.from({ length: 4 }, (_, i) => ({
    url: `${BASE_URL}/static/thumbnails/${video.id}/thumb_${i}.jpg`,
    timestamp: video.duration ? (video.duration / 4) * i : i * 15,
  }));

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-hidden p-4">
        <VideoPlayer
          ref={playerRef}
          videoUrl={videoUrl}
        />
      </div>
      <ThumbnailStrip
        thumbnails={thumbnails}
        onSeek={(t) => playerRef.current?.seekTo(t)}
      />
    </div>
  );
}
