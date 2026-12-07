"use client";
import {
  useRef,
  useState,
  useImperativeHandle,
  forwardRef,
  useEffect,
} from "react";
import { Play, Pause, Volume2, VolumeX } from "lucide-react";

export interface VideoPlayerHandle {
  seekTo: (time: number) => void;
}

interface VideoPlayerProps {
  videoUrl: string;
  posterUrl?: string;
  onTimeUpdate?: (time: number) => void;
}

function formatTimestamp(secs: number): string {
  const h = Math.floor(secs / 3600);
  const m = Math.floor((secs % 3600) / 60);
  const s = Math.floor(secs % 60);
  const ms = Math.floor((secs % 1) * 1000);
  return [
    h.toString().padStart(2, "0"),
    m.toString().padStart(2, "0"),
    s.toString().padStart(2, "0"),
  ].join(":") + `.${ms.toString().padStart(3, "0")}`;
}

const VideoPlayer = forwardRef<VideoPlayerHandle, VideoPlayerProps>(
  function VideoPlayer({ videoUrl, posterUrl, onTimeUpdate }, ref) {
    const videoRef = useRef<HTMLVideoElement>(null);
    const [playing, setPlaying] = useState(false);
    const [currentTime, setCurrentTime] = useState(0);
    const [duration, setDuration] = useState(0);
    const [volume, setVolume] = useState(1);
    const [muted, setMuted] = useState(false);

    useImperativeHandle(ref, () => ({
      seekTo(time: number) {
        if (videoRef.current) {
          videoRef.current.currentTime = time;
        }
      },
    }));

    useEffect(() => {
      const v = videoRef.current;
      if (!v) return;
      v.volume = volume;
      v.muted = muted;
    }, [volume, muted]);

    function togglePlay() {
      const v = videoRef.current;
      if (!v) return;
      if (v.paused) {
        v.play();
        setPlaying(true);
      } else {
        v.pause();
        setPlaying(false);
      }
    }

    function handleTimeUpdate() {
      const v = videoRef.current;
      if (!v) return;
      setCurrentTime(v.currentTime);
      onTimeUpdate?.(v.currentTime);
    }

    function handleSeek(e: React.ChangeEvent<HTMLInputElement>) {
      const time = parseFloat(e.target.value);
      if (videoRef.current) videoRef.current.currentTime = time;
      setCurrentTime(time);
    }

    function handleVolumeChange(e: React.ChangeEvent<HTMLInputElement>) {
      const v = parseFloat(e.target.value);
      setVolume(v);
      if (videoRef.current) videoRef.current.volume = v;
    }

    return (
      <div className="flex flex-col bg-black rounded-md overflow-hidden">
        <video
          ref={videoRef}
          src={videoUrl}
          poster={posterUrl}
          className="w-full"
          onTimeUpdate={handleTimeUpdate}
          onLoadedMetadata={() =>
            setDuration(videoRef.current?.duration ?? 0)
          }
          onPlay={() => setPlaying(true)}
          onPause={() => setPlaying(false)}
          onEnded={() => setPlaying(false)}
        />
        <div className="bg-surface p-2 space-y-2">
          <input
            type="range"
            min={0}
            max={duration || 0}
            step={0.1}
            value={currentTime}
            onChange={handleSeek}
            className="w-full accent-indigo-500 h-1"
          />
          <div className="flex items-center gap-3">
            <button
              onClick={togglePlay}
              className="text-text-primary hover:text-accent transition-colors"
            >
              {playing ? <Pause size={18} /> : <Play size={18} />}
            </button>
            <span className="text-xs font-mono text-text-secondary tabular-nums">
              {formatTimestamp(currentTime)}
            </span>
            <div className="flex items-center gap-1 ml-auto">
              <button
                onClick={() => setMuted((m) => !m)}
                className="text-text-secondary hover:text-text-primary"
              >
                {muted || volume === 0 ? (
                  <VolumeX size={16} />
                ) : (
                  <Volume2 size={16} />
                )}
              </button>
              <input
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={muted ? 0 : volume}
                onChange={handleVolumeChange}
                className="w-16 accent-indigo-500 h-1"
              />
            </div>
          </div>
        </div>
      </div>
    );
  }
);

export default VideoPlayer;
