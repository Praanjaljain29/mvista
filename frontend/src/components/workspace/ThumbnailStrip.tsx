"use client";

interface Thumbnail {
  url: string;
  timestamp: number;
}

interface ThumbnailStripProps {
  thumbnails: Thumbnail[];
  onSeek: (time: number) => void;
}

function formatTs(secs: number): string {
  const m = Math.floor(secs / 60);
  const s = Math.floor(secs % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function ThumbnailStrip({
  thumbnails,
  onSeek,
}: ThumbnailStripProps) {
  const items = thumbnails.slice(0, 4);
  if (items.length === 0) return null;

  return (
    <div className="flex gap-2 p-2 bg-surface border-t border-border overflow-x-auto">
      {items.map((thumb, i) => (
        <button
          key={i}
          onClick={() => onSeek(thumb.timestamp)}
          className="flex-shrink-0 group relative rounded overflow-hidden border border-border hover:border-accent transition-colors"
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={thumb.url}
            alt={`Frame at ${formatTs(thumb.timestamp)}`}
            className="w-20 h-12 object-cover"
          />
          <span className="absolute bottom-0 left-0 right-0 bg-black/60 text-xs text-center text-white py-0.5">
            {formatTs(thumb.timestamp)}
          </span>
        </button>
      ))}
    </div>
  );
}
