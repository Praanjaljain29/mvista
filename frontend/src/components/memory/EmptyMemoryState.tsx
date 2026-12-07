import { Database } from "lucide-react";

interface EmptyMemoryStateProps {
  entity: string;
}

export default function EmptyMemoryState({ entity }: EmptyMemoryStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center gap-3">
      <Database size={40} className="text-text-secondary/40" />
      <div>
        <p className="text-sm font-medium text-text-secondary capitalize">
          No {entity} records yet.
        </p>
        <p className="text-xs text-text-secondary/60 mt-1 max-w-xs">
          Future AI processing modules will populate this section.
        </p>
      </div>
    </div>
  );
}
