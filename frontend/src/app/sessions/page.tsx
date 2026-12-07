"use client";
import { useState, useEffect, useCallback } from "react";
import { listSessions } from "@/lib/api";
import type { SessionResponse } from "@/lib/types";
import SessionList from "@/components/sessions/SessionList";
import CreateSessionModal from "@/components/sessions/CreateSessionModal";
import Button from "@/components/shared/Button";
import { Plus } from "lucide-react";

export default function SessionsPage() {
  const [sessions, setSessions] = useState<SessionResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);

  const fetchSessions = useCallback(async () => {
    try {
      const data = await listSessions(0, 100);
      setSessions(data.items);
    } catch {
      // backend offline — keep empty list
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]);

  function handleCreated(session: SessionResponse) {
    setSessions((prev) => [session, ...prev]);
  }

  function handleDeleted(id: number) {
    setSessions((prev) => prev.filter((s) => s.id !== id));
  }

  function handleRenamed(updated: SessionResponse) {
    setSessions((prev) =>
      prev.map((s) => (s.id === updated.id ? updated : s))
    );
  }

  return (
    <div className="p-6">
      <div className="mb-6 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-text-primary">
          Video Sessions
        </h2>
        <Button
          variant="primary"
          size="sm"
          onClick={() => setShowCreate(true)}
        >
          <Plus size={14} className="mr-1" />
          New Session
        </Button>
      </div>

      {loading ? (
        <p className="text-sm text-text-secondary">Loading…</p>
      ) : (
        <SessionList
          sessions={sessions}
          onDeleted={handleDeleted}
          onRenamed={handleRenamed}
        />
      )}

      <CreateSessionModal
        isOpen={showCreate}
        onClose={() => setShowCreate(false)}
        onCreated={handleCreated}
      />
    </div>
  );
}
