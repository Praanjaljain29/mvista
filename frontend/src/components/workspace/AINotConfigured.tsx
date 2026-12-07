import { AlertTriangle } from "lucide-react";

export default function AINotConfigured() {
  return (
    <div
      className="flex items-start gap-2 rounded-md p-3 text-sm"
      style={{ backgroundColor: "#f59e0b1a", border: "1px solid #f59e0b40" }}
    >
      <AlertTriangle
        size={16}
        style={{ color: "#f59e0b", flexShrink: 0, marginTop: 2 }}
      />
      <span style={{ color: "#f59e0b" }}>
        AI conversational intelligence is not yet configured. Messages are
        saved for future use.
      </span>
    </div>
  );
}
