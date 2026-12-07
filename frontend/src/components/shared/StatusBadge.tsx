import { clsx } from "clsx";

interface StatusBadgeProps {
  status: string;
}

const colorMap: Record<string, string> = {
  queued: "bg-gray-700 text-gray-300",
  running: "bg-indigo-900 text-accent",
  completed: "bg-green-900 text-success",
  failed: "bg-red-900 text-error",
  cancelled: "bg-gray-800 text-text-secondary",
  ready: "bg-green-900 text-success",
  pending: "bg-yellow-900 text-warning",
  not_configured: "bg-yellow-900 text-warning",
  NOT_CONFIGURED: "bg-yellow-900 text-warning",
};

export default function StatusBadge({ status }: StatusBadgeProps) {
  const classes =
    colorMap[status] ?? "bg-gray-700 text-gray-300";
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium",
        classes
      )}
    >
      {status}
    </span>
  );
}
