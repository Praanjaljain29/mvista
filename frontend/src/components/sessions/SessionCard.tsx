"use client";
import { useState } from "react";
import Link from "next/link";
import { format } from "date-fns";
import type { SessionResponse } from "@/lib/types";
import Button from "@/components/shared/Button";
import Modal from "@/components/shared/Modal";
import Input from "@/components/shared/Input";
import { updateSession, deleteSession } from "@/lib/api";

interface SessionCardProps {
  session: SessionResponse;
  onDeleted: (id: number) => void;
  onRenamed: (updated: SessionResponse) => void;
}

export default function SessionCard({
  session,
  onDeleted,
  onRenamed,
}: SessionCardProps) {
  const [showDelete, setShowDelete] = useState(false);
  const [showRename, setShowRename] = useState(false);
  const [newTitle, setNewTitle] = useState(session.title);
  const [loading, setLoading] = useState(false);

  async function handleDelete() {
    setLoading(true);
    try {
      await deleteSession(session.id);
      onDeleted(session.id);
    } finally {
      setLoading(false);
      setShowDelete(false);
    }
  }

  async function handleRename() {
    if (!newTitle.trim()) return;
    setLoading(true);
    try {
      const updated = await updateSession(session.id, {
        title: newTitle.trim(),
      });
      onRenamed(updated);
    } finally {
      setLoading(false);
      setShowRename(false);
    }
  }

  return (
    <>
      <div className="rounded-lg border border-border bg-surface p-4 flex flex-col gap-3">
        <div>
          <h3 className="font-semibold text-text-primary truncate">
            {session.title}
          </h3>
          {session.description && (
            <p className="text-xs text-text-secondary mt-1 truncate">
              {session.description}
            </p>
          )}
          <p className="text-xs text-text-secondary mt-1">
            {format(new Date(session.created_at), "MMM d, yyyy")}
          </p>
        </div>
        <div className="flex gap-2">
          <Link href={`/sessions/${session.id}`} className="flex-1">
            <Button variant="primary" size="sm" className="w-full">
              Open
            </Button>
          </Link>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => {
              setNewTitle(session.title);
              setShowRename(true);
            }}
          >
            Rename
          </Button>
          <Button
            variant="danger"
            size="sm"
            onClick={() => setShowDelete(true)}
          >
            Delete
          </Button>
        </div>
      </div>

      <Modal
        isOpen={showDelete}
        onClose={() => setShowDelete(false)}
        title="Delete Session"
      >
        <p className="text-sm text-text-secondary mb-4">
          Are you sure you want to delete &ldquo;{session.title}&rdquo;? This
          will remove all associated videos and data.
        </p>
        <div className="flex gap-2 justify-end">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => setShowDelete(false)}
          >
            Cancel
          </Button>
          <Button
            variant="danger"
            size="sm"
            onClick={handleDelete}
            disabled={loading}
          >
            {loading ? "Deleting…" : "Delete"}
          </Button>
        </div>
      </Modal>

      <Modal
        isOpen={showRename}
        onClose={() => setShowRename(false)}
        title="Rename Session"
      >
        <div className="space-y-4">
          <Input
            label="New title"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="Session title"
          />
          <div className="flex gap-2 justify-end">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setShowRename(false)}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              size="sm"
              onClick={handleRename}
              disabled={loading || !newTitle.trim()}
            >
              {loading ? "Saving…" : "Save"}
            </Button>
          </div>
        </div>
      </Modal>
    </>
  );
}
