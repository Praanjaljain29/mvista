"use client";
import Button from "@/components/shared/Button";

interface Column {
  key: string;
  label: string;
}

interface MemoryTableProps {
  columns: Column[];
  rows: Record<string, unknown>[];
  page: number;
  total: number;
  onPageChange: (p: number) => void;
}

export default function MemoryTable({
  columns,
  rows,
  page,
  total,
  onPageChange,
}: MemoryTableProps) {
  const pageSize = 50;
  const totalPages = Math.ceil(total / pageSize);

  return (
    <div className="flex flex-col gap-3">
      <div className="overflow-x-auto rounded-lg border border-border">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-surface/80">
              {columns.map((col) => (
                <th
                  key={col.key}
                  className="px-4 py-2 text-left text-xs font-medium text-text-secondary uppercase tracking-wide"
                >
                  {col.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr
                key={i}
                className={`border-b border-border/40 ${
                  i % 2 === 0 ? "bg-background" : "bg-surface/30"
                } hover:bg-border/40`}
              >
                {columns.map((col) => (
                  <td key={col.key} className="px-4 py-2 text-text-primary">
                    {String(row[col.key] ?? "—")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <span className="text-xs text-text-secondary">
            Page {page + 1} of {totalPages} ({total} records)
          </span>
          <div className="flex gap-2">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => onPageChange(page - 1)}
              disabled={page === 0}
            >
              Previous
            </Button>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => onPageChange(page + 1)}
              disabled={page >= totalPages - 1}
            >
              Next
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
