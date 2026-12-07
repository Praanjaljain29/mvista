"use client";
import { useState } from "react";
import Button from "@/components/shared/Button";

interface MemoryRecordFormProps {
  entityType: string;
  onSubmit: (data: unknown) => void;
  onClose: () => void;
}

export default function MemoryRecordForm({
  entityType,
  onSubmit,
  onClose,
}: MemoryRecordFormProps) {
  const [jsonText, setJsonText] = useState("{}");
  const [error, setError] = useState<string | null>(null);

  function handleSubmit() {
    try {
      const data = JSON.parse(jsonText);
      setError(null);
      onSubmit(data);
    } catch {
      setError("Invalid JSON — please fix before submitting.");
    }
  }

  return (
    <div className="rounded-lg border border-warning/40 bg-warning/5 p-4 space-y-3">
      <p className="text-xs font-semibold text-warning uppercase tracking-wide">
        Development: Manual Record Entry
      </p>
      <p className="text-xs text-text-secondary">
        Entity type: <span className="text-text-primary">{entityType}</span>
      </p>
      <div className="flex flex-col gap-1">
        <label className="text-xs text-text-secondary">
          JSON payload
        </label>
        <textarea
          value={jsonText}
          onChange={(e) => setJsonText(e.target.value)}
          rows={6}
          className="rounded-md border border-border bg-surface px-3 py-2 text-xs font-mono text-text-primary focus:outline-none focus:ring-2 focus:ring-accent focus:ring-offset-2 focus:ring-offset-background resize-y"
        />
        {error && <p className="text-xs text-error">{error}</p>}
      </div>
      <div className="flex gap-2 justify-end">
        <Button variant="secondary" size="sm" onClick={onClose}>
          Cancel
        </Button>
        <Button variant="primary" size="sm" onClick={handleSubmit}>
          Submit
        </Button>
      </div>
    </div>
  );
}
