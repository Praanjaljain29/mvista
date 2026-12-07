"use client";
import { useState, useEffect, useCallback, Suspense } from "react";
import { useSearchParams } from "next/navigation";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function apiFetch(path: string) {
  const res = await fetch(`${BASE_URL}${path}`);
  if (!res.ok) return null;
  return res.json();
}

// ── Section badge ────────────────────────────────────────────────────────────
function Badge({ label, count, active, onClick }: {
  label: string; count: number; active: boolean; onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors w-full text-left ${
        active
          ? "bg-indigo-600/20 text-indigo-400 border border-indigo-500/40"
          : "text-gray-400 hover:bg-white/5 hover:text-white border border-transparent"
      }`}
    >
      <span className="flex-1">{label}</span>
      <span className={`text-xs px-1.5 py-0.5 rounded-full ${
        count > 0 ? "bg-indigo-500/30 text-indigo-300" : "bg-white/5 text-gray-500"
      }`}>{count}</span>
    </button>
  );
}

// ── Status dot ───────────────────────────────────────────────────────────────
function Dot({ done }: { done: boolean }) {
  return (
    <span className={`inline-block w-2 h-2 rounded-full mr-2 ${done ? "bg-green-500" : "bg-gray-600"}`} />
  );
}

// ── Table renderer ───────────────────────────────────────────────────────────
function DataTable({ rows, cols }: { rows: Record<string, unknown>[]; cols: string[] }) {
  if (rows.length === 0) return (
    <div className="text-center py-12 text-gray-500 text-sm">No records yet — run the AI pipeline first.</div>
  );
  return (
    <div className="overflow-x-auto rounded-lg border border-white/10">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-white/10 bg-white/5">
            {cols.map(c => (
              <th key={c} className="px-4 py-2 text-left text-xs font-medium text-gray-400 uppercase tracking-wide whitespace-nowrap">{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className={`border-b border-white/5 hover:bg-white/5 ${i % 2 === 0 ? "" : "bg-white/[0.02]"}`}>
              {cols.map(c => (
                <td key={c} className="px-4 py-2 text-gray-200 max-w-xs truncate" title={String(row[c] ?? "")}>
                  {String(row[c] ?? "—")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// ── Main content ─────────────────────────────────────────────────────────────
function MemoryPageContent() {
  const searchParams = useSearchParams();
  const videoId = searchParams.get("video_id") ? Number(searchParams.get("video_id")) : null;

  const [section, setSection] = useState<"overview" | "frames" | "clips" | "captions" | "embeddings" | "summary">("overview");
  const [state, setState] = useState<Record<string, unknown> | null>(null);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [data, setData] = useState<Record<string, unknown>[] | null>(null);
  const [summary, setSummary] = useState<{ summary: string | null; model: string | null } | null>(null);
  const [loading, setLoading] = useState(false);

  const loadState = useCallback(async () => {
    if (!videoId) return;
    const res = await apiFetch(`/api/memory/ai-state?video_id=${videoId}`);
    if (res) {
      setState(res.state);
      setCounts(res.counts);
    }
  }, [videoId]);

  useEffect(() => { loadState(); }, [loadState]);

  useEffect(() => {
    if (!videoId || section === "overview") return;
    setLoading(true);
    setData(null);
    setSummary(null);

    const endpoints: Record<string, string> = {
      frames:     `/api/memory/ai-frames?video_id=${videoId}`,
      clips:      `/api/memory/ai-clips?video_id=${videoId}`,
      captions:   `/api/memory/ai-captions?video_id=${videoId}`,
      embeddings: `/api/memory/ai-embeddings?video_id=${videoId}`,
      summary:    `/api/memory/ai-summary?video_id=${videoId}`,
    };

    apiFetch(endpoints[section]).then(res => {
      if (section === "summary") {
        setSummary(res);
      } else {
        setData(Array.isArray(res) ? res : []);
      }
      setLoading(false);
    });
  }, [section, videoId]);

  if (!videoId) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <p className="text-gray-400 text-sm mb-2">No video selected.</p>
          <p className="text-gray-500 text-xs">
            Go to <a href="/sessions" className="text-indigo-400 hover:underline">Sessions</a>,
            open a session, and append <code className="bg-white/10 px-1 rounded">?video_id=N</code> to this URL.
          </p>
        </div>
      </div>
    );
  }

  const navItems = [
    { key: "overview",   label: "Overview",   count: 0 },
    { key: "frames",     label: "Frames",     count: counts.frames ?? 0 },
    { key: "clips",      label: "Clips",      count: counts.clips ?? 0 },
    { key: "captions",   label: "Captions",   count: counts.captions ?? 0 },
    { key: "embeddings", label: "Embeddings", count: counts.embeddings ?? 0 },
    { key: "summary",    label: "Summary",    count: counts.summary ?? 0 },
  ] as const;

  return (
    <div className="flex h-[calc(100vh-3.5rem)] overflow-hidden">
      {/* Sidebar */}
      <div className="w-52 border-r border-white/10 overflow-y-auto p-3 flex flex-col gap-1">
        <p className="text-xs text-gray-500 uppercase tracking-wider px-2 pb-1 pt-1">AI Memory</p>
        {navItems.map(n => (
          <Badge
            key={n.key}
            label={n.label}
            count={n.count}
            active={section === n.key}
            onClick={() => setSection(n.key as typeof section)}
          />
        ))}
        <div className="mt-auto pt-4">
          <button
            onClick={loadState}
            className="text-xs text-gray-500 hover:text-gray-300 w-full text-left px-2"
          >
            ↻ Refresh counts
          </button>
        </div>
      </div>

      {/* Main */}
      <div className="flex-1 overflow-y-auto p-6">

        {/* Overview */}
        {section === "overview" && (
          <div className="max-w-2xl space-y-6">
            <h1 className="text-lg font-semibold text-white">Memory Overview — Video #{videoId}</h1>

            {/* Pipeline stages */}
            <div className="rounded-lg border border-white/10 bg-white/[0.03] p-4 space-y-3">
              <p className="text-sm font-medium text-gray-300 mb-1">Pipeline Stages</p>
              {[
                { key: "visual_encoded",    label: "Stage A — Visual Encoding (EXP08)" },
                { key: "temporal_encoded",  label: "Stage B — Temporal Encoding (EXP09)" },
                { key: "captions_generated",label: "Stage C — BLIP Captioning" },
                { key: "summary_generated", label: "Stage D — Qwen Summary" },
                { key: "embeddings_indexed",label: "Stage E — Embedding Index (MiniLM)" },
              ].map(s => (
                <div key={s.key} className="flex items-center text-sm">
                  <Dot done={!!(state?.[s.key])} />
                  <span className={state?.[s.key] ? "text-gray-200" : "text-gray-500"}>{s.label}</span>
                  <span className={`ml-auto text-xs ${state?.[s.key] ? "text-green-400" : "text-gray-600"}`}>
                    {state?.[s.key] ? "done" : "pending"}
                  </span>
                </div>
              ))}
            </div>

            {/* Record counts */}
            <div className="rounded-lg border border-white/10 bg-white/[0.03] p-4">
              <p className="text-sm font-medium text-gray-300 mb-3">Stored Records</p>
              <div className="grid grid-cols-2 gap-3">
                {[
                  { label: "Frames",     value: counts.frames ?? 0 },
                  { label: "Clips",      value: counts.clips ?? 0 },
                  { label: "Captions",   value: counts.captions ?? 0 },
                  { label: "Embeddings", value: counts.embeddings ?? 0 },
                  { label: "Summary",    value: counts.summary ?? 0 },
                ].map(c => (
                  <div key={c.label} className="bg-white/5 rounded-lg p-3">
                    <p className="text-2xl font-bold text-white">{c.value}</p>
                    <p className="text-xs text-gray-400">{c.label}</p>
                  </div>
                ))}
              </div>
            </div>

            {Object.values(counts).every(v => v === 0) && (
              <p className="text-sm text-yellow-400/80 bg-yellow-500/10 border border-yellow-500/20 rounded-lg p-3">
                No AI memory found for this video. Upload a video and trigger the AI pipeline to generate memory.
              </p>
            )}
          </div>
        )}

        {/* Frames */}
        {section === "frames" && (
          <div className="space-y-3">
            <h2 className="text-base font-semibold text-white">Frames <span className="text-gray-500 font-normal text-sm">— extracted at 1 FPS by EXP08 visual encoder</span></h2>
            {loading ? <p className="text-gray-500 text-sm">Loading…</p> : (
              <DataTable rows={data ?? []} cols={["id", "timestamp", "thumbnail_path"]} />
            )}
          </div>
        )}

        {/* Clips */}
        {section === "clips" && (
          <div className="space-y-3">
            <h2 className="text-base font-semibold text-white">Temporal Clips <span className="text-gray-500 font-normal text-sm">— 5-frame chunks from EXP09 temporal encoder</span></h2>
            {loading ? <p className="text-gray-500 text-sm">Loading…</p> : (
              <DataTable rows={data ?? []} cols={["id", "start_time", "end_time", "duration", "description"]} />
            )}
          </div>
        )}

        {/* Captions */}
        {section === "captions" && (
          <div className="space-y-3">
            <h2 className="text-base font-semibold text-white">Frame Captions <span className="text-gray-500 font-normal text-sm">— generated by BLIP per keyframe</span></h2>
            {loading ? <p className="text-gray-500 text-sm">Loading…</p> : (
              <DataTable rows={data ?? []} cols={["id", "timestamp", "caption", "model"]} />
            )}
          </div>
        )}

        {/* Embeddings */}
        {section === "embeddings" && (
          <div className="space-y-3">
            <h2 className="text-base font-semibold text-white">Semantic Embeddings <span className="text-gray-500 font-normal text-sm">— MiniLM 384-dim vectors for hybrid retrieval</span></h2>
            {loading ? <p className="text-gray-500 text-sm">Loading…</p> : (
              <DataTable rows={data ?? []} cols={["id", "start_time", "end_time", "text", "dim", "model"]} />
            )}
          </div>
        )}

        {/* Summary */}
        {section === "summary" && (
          <div className="space-y-3 max-w-2xl">
            <h2 className="text-base font-semibold text-white">Video Summary <span className="text-gray-500 font-normal text-sm">— generated by Qwen2.5</span></h2>
            {loading ? <p className="text-gray-500 text-sm">Loading…</p> : summary ? (
              summary.summary ? (
                <div className="rounded-lg border border-white/10 bg-white/[0.03] p-5">
                  <p className="text-gray-200 leading-relaxed whitespace-pre-wrap text-sm">{summary.summary}</p>
                  <p className="text-xs text-gray-500 mt-4">Model: {summary.model}</p>
                </div>
              ) : (
                <p className="text-sm text-yellow-400/80 bg-yellow-500/10 border border-yellow-500/20 rounded-lg p-3">
                  Summary not yet generated — AI pipeline stage D must complete first.
                </p>
              )
            ) : null}
          </div>
        )}

      </div>
    </div>
  );
}

export default function MemoryPage() {
  return (
    <Suspense fallback={<div className="p-6 text-sm text-gray-400">Loading…</div>}>
      <MemoryPageContent />
    </Suspense>
  );
}
