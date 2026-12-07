import { getProviderStatus } from "@/lib/api";
import type { ProviderStatusResponse } from "@/lib/types";
import StatusBadge from "@/components/shared/StatusBadge";

export default async function SettingsPage() {
  let providerStatus: ProviderStatusResponse | null = null;

  try {
    providerStatus = await getProviderStatus();
  } catch {
    // backend offline — render fallback
  }

  const ENV_VARS = [
    { key: "DATABASE_URL", desc: "SQLite database file path" },
    { key: "DATA_DIR", desc: "Root directory for file storage" },
    { key: "MAX_UPLOAD_SIZE_MB", desc: "Maximum video upload size in MB" },
    { key: "ALLOWED_VIDEO_EXTENSIONS", desc: "Comma-separated allowed extensions" },
    { key: "FFMPEG_PATH", desc: "Path to ffmpeg binary" },
    { key: "FFPROBE_PATH", desc: "Path to ffprobe binary" },
    { key: "LOG_LEVEL", desc: "Application log level" },
    { key: "CORS_ORIGINS", desc: "Allowed CORS origins" },
    { key: "NEXT_PUBLIC_API_URL", desc: "Frontend API base URL" },
  ];

  return (
    <div className="p-6 max-w-4xl space-y-8">
      {/* AI Provider Status */}
      <section>
        <h2 className="text-base font-semibold text-text-primary mb-3">
          AI Provider Status
        </h2>
        {!providerStatus ? (
          <div className="rounded-lg border border-error/40 bg-error/10 p-4">
            <p className="text-sm text-error">
              Backend offline — start the server to see provider status.
            </p>
          </div>
        ) : (
          <div className="rounded-lg border border-border overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-surface/80">
                  <th className="px-4 py-2 text-left text-xs font-medium text-text-secondary uppercase tracking-wide">
                    Provider
                  </th>
                  <th className="px-4 py-2 text-left text-xs font-medium text-text-secondary uppercase tracking-wide">
                    Description
                  </th>
                  <th className="px-4 py-2 text-right text-xs font-medium text-text-secondary uppercase tracking-wide">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody>
                {providerStatus.providers.map((p, i) => (
                  <tr
                    key={p.name}
                    className={`border-b border-border/40 ${
                      i % 2 === 0 ? "bg-background" : "bg-surface/30"
                    }`}
                  >
                    <td className="px-4 py-2 font-medium text-text-primary">
                      {p.name}
                    </td>
                    <td className="px-4 py-2 text-text-secondary">
                      {p.description}
                    </td>
                    <td className="px-4 py-2 text-right">
                      <StatusBadge status={p.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* System Configuration */}
      <section>
        <h2 className="text-base font-semibold text-text-primary mb-3">
          System Configuration
        </h2>
        <p className="text-sm text-text-secondary mb-4">
          Configuration is managed via environment variables. See{" "}
          <code className="text-accent">.env.example</code> for all available
          options.
        </p>
        <div className="rounded-lg border border-border overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-surface/80">
                <th className="px-4 py-2 text-left text-xs font-medium text-text-secondary uppercase tracking-wide">
                  Variable
                </th>
                <th className="px-4 py-2 text-left text-xs font-medium text-text-secondary uppercase tracking-wide">
                  Description
                </th>
              </tr>
            </thead>
            <tbody>
              {ENV_VARS.map((v, i) => (
                <tr
                  key={v.key}
                  className={`border-b border-border/40 ${
                    i % 2 === 0 ? "bg-background" : "bg-surface/30"
                  }`}
                >
                  <td className="px-4 py-2 font-mono text-xs text-accent">
                    {v.key}
                  </td>
                  <td className="px-4 py-2 text-text-secondary">{v.desc}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* About */}
      <section>
        <h2 className="text-base font-semibold text-text-primary mb-3">
          About
        </h2>
        <div className="rounded-lg border border-border bg-surface p-4 space-y-2">
          <div className="flex items-center gap-2">
            <span className="text-lg font-bold text-accent">VISTA</span>
            <span className="text-xs text-text-secondary">v2.0.0</span>
          </div>
          <p className="text-sm text-text-secondary">
            VISTA is an intelligent video memory and understanding platform. In
            this phase, the software platform and infrastructure are being built
            to support future AI processing modules including video
            understanding, memory extraction, and agent intelligence.
          </p>
          <p className="text-xs text-text-secondary">
            See <code className="text-accent">docs/</code> for architecture and
            API documentation.
          </p>
        </div>
      </section>
    </div>
  );
}
