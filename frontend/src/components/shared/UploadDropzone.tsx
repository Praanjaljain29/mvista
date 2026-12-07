"use client";
import { useState, useRef, DragEvent, ChangeEvent } from "react";
import { Upload } from "lucide-react";
import { clsx } from "clsx";

const ALLOWED_EXTENSIONS = ["mp4", "mov", "mkv", "avi", "webm"];

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

interface UploadDropzoneProps {
  onFile: (file: File) => void;
}

export default function UploadDropzone({ onFile }: UploadDropzoneProps) {
  const [dragging, setDragging] = useState(false);
  const [selected, setSelected] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  function validate(file: File): boolean {
    const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      setError(
        `Unsupported file type ".${ext}". Allowed: ${ALLOWED_EXTENSIONS.join(", ")}`
      );
      return false;
    }
    setError(null);
    return true;
  }

  function handleFile(file: File) {
    if (!validate(file)) return;
    setSelected(file);
    onFile(file);
  }

  function handleDragOver(e: DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragging(true);
  }

  function handleDragLeave() {
    setDragging(false);
  }

  function handleDrop(e: DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  }

  return (
    <div
      className={clsx(
        "flex flex-col items-center justify-center rounded-lg border-2 border-dashed p-6 cursor-pointer transition-colors",
        dragging
          ? "border-accent bg-indigo-950/30"
          : "border-border hover:border-accent/60 bg-surface/50"
      )}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        className="hidden"
        accept=".mp4,.mov,.mkv,.avi,.webm"
        onChange={handleChange}
      />
      <Upload className="mb-2 text-text-secondary" size={32} />
      {selected ? (
        <div className="text-center">
          <p className="text-sm font-medium text-text-primary">
            {selected.name}
          </p>
          <p className="text-xs text-text-secondary">
            {formatBytes(selected.size)}
          </p>
        </div>
      ) : (
        <div className="text-center">
          <p className="text-sm text-text-secondary">
            Drag & drop a video here, or click to browse
          </p>
          <p className="text-xs text-text-secondary mt-1">
            Supported: {ALLOWED_EXTENSIONS.join(", ")}
          </p>
        </div>
      )}
      {error && (
        <p className="mt-2 text-xs text-error">{error}</p>
      )}
    </div>
  );
}
