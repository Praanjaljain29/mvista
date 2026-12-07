"use client";
import { useState, useRef, useEffect } from "react";
import type {
  ConversationResponse,
  MessageResponse,
  AIStatusResponse,
  QAEvidenceItem,
} from "@/lib/types";
import AINotConfigured from "./AINotConfigured";
import MessageBubble from "./MessageBubble";
import EvidencePanel from "./EvidencePanel";
import Button from "@/components/shared/Button";
import { sendMessage, getConversationEvidence } from "@/lib/api";
import { Send, CheckCircle2 } from "lucide-react";

const ABSTAIN_PREFIX =
  "I do not have information about that in the stored memory";

interface ChatPanelProps {
  conversation: ConversationResponse | null;
  messages: MessageResponse[];
  videoId: number | null;
  aiStatus: AIStatusResponse | null;
}

function aiMemoryActive(status: AIStatusResponse | null): boolean {
  if (!status) return false;
  return (
    status.embeddings_indexed ||
    status.visual_encoded ||
    status.temporal_encoded ||
    status.captions_generated ||
    status.summary_generated
  );
}

export default function ChatPanel({
  conversation,
  messages: initialMessages,
  videoId,
  aiStatus,
}: ChatPanelProps) {
  const [messages, setMessages] = useState<MessageResponse[]>(initialMessages);
  const [text, setText] = useState("");
  const [sending, setSending] = useState(false);
  const [evidence, setEvidence] = useState<QAEvidenceItem[]>([]);
  const [lastAbstained, setLastAbstained] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setMessages(initialMessages);
  }, [initialMessages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function refreshEvidence() {
    if (!conversation) return;
    try {
      const data = await getConversationEvidence(conversation.id);
      setEvidence(data.items);
    } catch {
      setEvidence([]);
    }
  }

  async function handleSend() {
    if (!text.trim() || !conversation || sending) return;
    const content = text.trim();
    setText("");
    setSending(true);
    try {
      const result = await sendMessage(conversation.id, {
        role: "user",
        content,
        video_id: videoId ?? undefined,
      });
      setMessages((prev) => [...prev, ...result.items]);

      // Detect abstention from the assistant reply content
      const assistantMsg = result.items.find((m) => m.role === "assistant");
      setLastAbstained(
        Boolean(assistantMsg?.content?.startsWith(ABSTAIN_PREFIX))
      );

      // Evidence is logged server-side; fetch the latest items
      if (videoId !== null) {
        await refreshEvidence();
      } else {
        setEvidence([]);
        setLastAbstained(false);
      }
    } catch {
      // restore on error
      setText(content);
    } finally {
      setSending(false);
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  const aiActive = aiMemoryActive(aiStatus);

  return (
    <div className="flex flex-col h-full">
      <div className="p-3 border-b border-border">
        {aiActive ? (
          <div className="flex items-center gap-2">
            <CheckCircle2 size={16} className="text-green-500" />
            <span className="text-xs font-medium text-green-500">
              AI Memory Active
            </span>
          </div>
        ) : (
          <AINotConfigured />
        )}
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {messages.length === 0 && (
          <p className="text-xs text-text-secondary text-center mt-4">
            No messages yet. Send a message to start the conversation.
          </p>
        )}
        {messages.map((m) => (
          <MessageBubble key={m.id} message={m} />
        ))}
        {lastAbstained && (
          <p className="text-xs text-yellow-500/80 text-center">
            No evidence found in this video&apos;s memory for that query.
          </p>
        )}
        <div ref={bottomRef} />
      </div>

      {evidence.length > 0 && (
        <EvidencePanel
          evidence={evidence}
          onTimestampClick={() => {
            // CenterPanel/VideoPlayer seek integration is deferred
          }}
        />
      )}

      <div className="border-t border-border p-3">
        {!conversation && (
          <p className="text-xs text-text-secondary mb-2">
            No conversation available.
          </p>
        )}
        <div className="flex gap-2 items-end">
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask about this video…"
            rows={2}
            disabled={!conversation || sending}
            className="flex-1 rounded-md border border-border bg-surface px-3 py-2 text-sm text-text-primary placeholder-text-secondary focus:outline-none focus:ring-2 focus:ring-accent focus:ring-offset-2 focus:ring-offset-background resize-none disabled:opacity-50"
          />
          <Button
            variant="primary"
            size="sm"
            onClick={handleSend}
            disabled={!conversation || sending || !text.trim()}
          >
            <Send size={14} />
          </Button>
        </div>
      </div>
    </div>
  );
}
