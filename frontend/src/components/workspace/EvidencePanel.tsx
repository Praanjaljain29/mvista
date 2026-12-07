"use client";
import type { QAEvidenceItem } from "@/lib/types";

interface EvidencePanelProps {
  evidence: QAEvidenceItem[];
  onTimestampClick: (ts: number) => void;
}

function formatTimestamp(ts: number | null): string {
  if (ts === null) return "—";
  const m = Math.floor(ts / 60);
  const s = Math.floor(ts % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function EvidencePanel({
  evidence,
  onTimestampClick,
}: EvidencePanelProps) {
  if (evidence.length === 0) {
    return (
      <p className="text-xs text-text-secondary text-center py-2">
        No evidence retrieved
      </p>
    );
  }

  return (
    <div className="max-h-56 overflow-y-auto space-y-2 p-2 border-t border-border">
      <p className="text-xs font-medium text-text-secondary uppercase tracking-wide">
        Evidence ({evidence.length})
      </p>
      {evidence.map((item, i) => (
        <div
          key={i}
          className="rounded-md border border-border bg-surface p-2"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="rounded bg-accent/20 px-1.5 py-0.5 text-xs font-medium text-accent">
              {item.source_type || "unknown"}
            </span>
            {item.timestamp !== null ? (
              <button
                type="button"
                onClick={() => onTimestampClick(item.timestamp as number)}
                className="text-xs text-text-secondary hover:text-accent font-mono"
                title="Jump to timestamp"
              >
                {formatTimestamp(item.timestamp)}
              </button>
            ) : (
              <span className="text-xs text-text-secondary font-mono">—</span>
            )}
          </div>
          <p className="mt-1 text-xs text-text-primary line-clamp-2">
            {item.text_content}
          </p>
          <div className="mt-1 flex items-center gap-2">
            <div className="h-1 flex-1 rounded-full bg-border overflow-hidden">
              <div
                className="h-full rounded-full bg-accent"
                style={{ width: `${Math.round(item.score * 100)}%` }}
              />
            </div>
            <span className="text-xs text-text-secondary">
              {Math.round(item.score * 100)}%
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}
