import Link from "next/link";
import type { SessionResponse } from "@/lib/types";
import { format } from "date-fns";

interface RecentSessionsProps {
  sessions: SessionResponse[];
}

export default function RecentSessions({ sessions }: RecentSessionsProps) {
  const recent = sessions.slice(0, 5);
  return (
    <div className="rounded-lg border border-border bg-surface p-5">
      <h2 className="mb-3 text-sm font-semibold text-text-primary">
        Recent Sessions
      </h2>
      {recent.length === 0 ? (
        <p className="text-sm text-text-secondary">No sessions yet.</p>
      ) : (
        <ul className="space-y-2">
          {recent.map((s) => (
            <li
              key={s.id}
              className="flex items-center justify-between rounded-md px-3 py-2 hover:bg-border transition-colors"
            >
              <div>
                <p className="text-sm font-medium text-text-primary">
                  {s.title}
                </p>
                <p className="text-xs text-text-secondary">
                  {format(new Date(s.created_at), "MMM d, yyyy")}
                </p>
              </div>
              <Link
                href={`/sessions/${s.id}`}
                className="text-xs text-accent hover:underline"
              >
                Open
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
