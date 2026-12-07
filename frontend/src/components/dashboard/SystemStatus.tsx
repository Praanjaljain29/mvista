import type { ProviderInfo } from "@/lib/types";
import StatusBadge from "@/components/shared/StatusBadge";
import { CheckCircle, XCircle } from "lucide-react";

interface SystemStatusProps {
  providers: ProviderInfo[];
  backendOnline: boolean;
}

export default function SystemStatus({
  providers,
  backendOnline,
}: SystemStatusProps) {
  return (
    <div className="rounded-lg border border-border bg-surface p-5">
      <h2 className="mb-3 text-sm font-semibold text-text-primary">
        System Status
      </h2>
      <div className="mb-3 flex items-center gap-2">
        {backendOnline ? (
          <>
            <CheckCircle size={16} className="text-success" />
            <span className="text-sm text-success">Backend online</span>
          </>
        ) : (
          <>
            <XCircle size={16} className="text-error" />
            <span className="text-sm text-error">Backend offline</span>
          </>
        )}
      </div>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border">
            <th className="pb-1 text-left text-xs text-text-secondary">
              Provider
            </th>
            <th className="pb-1 text-right text-xs text-text-secondary">
              Status
            </th>
          </tr>
        </thead>
        <tbody>
          {providers.map((p) => (
            <tr key={p.name} className="border-b border-border/40">
              <td className="py-1.5 text-text-secondary">{p.name}</td>
              <td className="py-1.5 text-right">
                <StatusBadge status={p.status} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
