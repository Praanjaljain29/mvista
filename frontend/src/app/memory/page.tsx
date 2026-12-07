"use client";
import { useState, useEffect, useCallback, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { listMemory } from "@/lib/api";
import MemoryNav from "@/components/memory/MemoryNav";
import EmptyMemoryState from "@/components/memory/EmptyMemoryState";
import MemoryTable from "@/components/memory/MemoryTable";

const ENTITY_COLUMNS: Record<string, { key: string; label: string }[]> = {
  frames: [
    { key: "id", label: "ID" },
    { key: "timestamp", label: "Timestamp" },
    { key: "thumbnail_path", label: "Thumbnail" },
    { key: "source_reference", label: "Source" },
  ],
  observations: [
    { key: "id", label: "ID" },
    { key: "timestamp", label: "Timestamp" },
    { key: "description", label: "Description" },
    { key: "source_type", label: "Source" },
    { key: "confidence", label: "Confidence" },
    { key: "status", label: "Status" },
  ],
  clips: [
    { key: "id", label: "ID" },
    { key: "start_time", label: "Start" },
    { key: "end_time", label: "End" },
    { key: "description", label: "Description" },
  ],
  events: [
    { key: "id", label: "ID" },
    { key: "start_time", label: "Start" },
    { key: "end_time", label: "End" },
    { key: "description", label: "Description" },
    { key: "confidence", label: "Confidence" },
    { key: "status", label: "Status" },
  ],
  entities: [
    { key: "id", label: "ID" },
    { key: "entity_type", label: "Type" },
    { key: "display_name", label: "Name" },
    { key: "description", label: "Description" },
    { key: "status", label: "Status" },
  ],
  relationships: [
    { key: "id", label: "ID" },
    { key: "source_id", label: "Source" },
    { key: "target_id", label: "Target" },
    { key: "relationship_type", label: "Type" },
    { key: "confidence", label: "Confidence" },
  ],
  evidence: [
    { key: "id", label: "ID" },
    { key: "source_type", label: "Source Type" },
    { key: "source_id", label: "Source ID" },
    { key: "timestamp", label: "Timestamp" },
    { key: "file_reference", label: "File" },
  ],
};

type MemoryEntityParam =
  | "frames"
  | "observations"
  | "clips"
  | "events"
  | "entities"
  | "relationships"
  | "evidence"
  | "entity-observations";

function MemoryPageContent() {
  const searchParams = useSearchParams();
  const entity = (searchParams.get("entity") ?? "frames") as MemoryEntityParam;
  const videoIdParam = searchParams.get("video_id");
  const videoId = videoIdParam ? Number(videoIdParam) : null;

  const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);

  const fetchRecords = useCallback(async () => {
    if (!videoId) return;
    setLoading(true);
    try {
      const data = await listMemory(entity, videoId, page * 50, 50);
      const arr = Array.isArray(data) ? data : [];
      setRows(arr as Record<string, unknown>[]);
      setTotal(arr.length);
    } catch {
      setRows([]);
      setTotal(0);
    } finally {
      setLoading(false);
    }
  }, [entity, videoId, page]);

  useEffect(() => {
    fetchRecords();
  }, [fetchRecords]);

  const columns =
    ENTITY_COLUMNS[entity as keyof typeof ENTITY_COLUMNS] ?? [
      { key: "id", label: "ID" },
    ];

  return (
    <div className="flex h-[calc(100vh-3.5rem)] overflow-hidden">
      <div className="w-48 border-r border-border overflow-y-auto">
        <MemoryNav current={entity} />
      </div>
      <div className="flex-1 overflow-y-auto p-6">
        {!videoId ? (
          <div className="flex items-center justify-center h-full">
            <p className="text-sm text-text-secondary">
              Select a video from the{" "}
              <a href="/sessions" className="text-accent hover:underline">
                Sessions page
              </a>{" "}
              to explore its memory records.
            </p>
          </div>
        ) : loading ? (
          <p className="text-sm text-text-secondary">Loading…</p>
        ) : rows.length === 0 ? (
          <EmptyMemoryState entity={entity} />
        ) : (
          <MemoryTable
            columns={columns}
            rows={rows}
            page={page}
            total={total}
            onPageChange={setPage}
          />
        )}
      </div>
    </div>
  );
}

export default function MemoryPage() {
  return (
    <Suspense fallback={<div className="p-6 text-sm text-text-secondary">Loading…</div>}>
      <MemoryPageContent />
    </Suspense>
  );
}
