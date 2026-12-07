import { getStats, getHealth, getProviderStatus } from "@/lib/api";
import type { StatsResponse, HealthResponse, ProviderStatusResponse } from "@/lib/types";
import StatsCard from "@/components/dashboard/StatsCard";
import RecentSessions from "@/components/dashboard/RecentSessions";
import SystemStatus from "@/components/dashboard/SystemStatus";
import { Video, FolderOpen, Cpu, HardDrive } from "lucide-react";

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  if (bytes < 1024 * 1024 * 1024)
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  return `${(bytes / 1024 / 1024 / 1024).toFixed(2)} GB`;
}

export default async function DashboardPage() {
  let stats: StatsResponse | null = null;
  let health: HealthResponse | null = null;
  let providerStatus: ProviderStatusResponse | null = null;
  let backendOnline = false;

  try {
    [stats, health, providerStatus] = await Promise.all([
      getStats(),
      getHealth(),
      getProviderStatus(),
    ]);
    backendOnline = health?.status === "ok";
  } catch {
    // Backend offline — render graceful fallback below
  }

  if (!stats) {
    return (
      <div className="p-6">
        <div className="mb-6 flex items-center gap-3 rounded-lg border border-warning/40 bg-warning/10 p-4">
          <span className="text-warning font-medium">
            Backend offline — start the server to see live data.
          </span>
        </div>
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          {["Sessions", "Videos", "Processing Jobs", "Storage"].map((l) => (
            <StatsCard key={l} label={l} value="—" icon={<Cpu size={20} />} />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatsCard
          label="Sessions"
          value={stats.session_count}
          icon={<FolderOpen size={20} />}
        />
        <StatsCard
          label="Videos"
          value={stats.video_count}
          icon={<Video size={20} />}
        />
        <StatsCard
          label="Processing Jobs"
          value={stats.job_count}
          icon={<Cpu size={20} />}
        />
        <StatsCard
          label="Storage Used"
          value={formatBytes(stats.storage_bytes_used)}
          icon={<HardDrive size={20} />}
        />
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <RecentSessions sessions={stats.recent_sessions} />
        <SystemStatus
          providers={providerStatus?.providers ?? []}
          backendOnline={backendOnline}
        />
      </div>
    </div>
  );
}
