"use client";
import type { SessionResponse } from "@/lib/types";
import SessionCard from "@/components/sessions/SessionCard";

interface SessionListProps {
  sessions: SessionResponse[];
  onDeleted: (id: number) => void;
  onRenamed: (updated: SessionResponse) => void;
}

export default function SessionList({
  sessions,
  onDeleted,
  onRenamed,
}: SessionListProps) {
  if (sessions.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <p className="text-text-secondary text-sm">
          No sessions yet — click &ldquo;New Session&rdquo; to create one.
        </p>
      </div>
    );
  }

  return (
    <div className="grid gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      {sessions.map((s) => (
        <SessionCard
          key={s.id}
          session={s}
          onDeleted={onDeleted}
          onRenamed={onRenamed}
        />
      ))}
    </div>
  );
}
