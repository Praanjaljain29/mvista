"use client";
import { useState, useRef, useEffect } from "react";
import type { ConversationResponse, MessageResponse } from "@/lib/types";
import AINotConfigured from "./AINotConfigured";
import MessageBubble from "./MessageBubble";
import Button from "@/components/shared/Button";
import { sendMessage } from "@/lib/api";
import { Send } from "lucide-react";

interface ChatPanelProps {
  conversation: ConversationResponse | null;
  messages: MessageResponse[];
}

export default function ChatPanel({
  conversation,
  messages: initialMessages,
}: ChatPanelProps) {
  const [messages, setMessages] = useState<MessageResponse[]>(initialMessages);
  const [text, setText] = useState("");
  const [sending, setSending] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setMessages(initialMessages);
  }, [initialMessages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function handleSend() {
    if (!text.trim() || !conversation || sending) return;
    const content = text.trim();
    setText("");
    setSending(true);
    try {
      const result = await sendMessage(conversation.id, {
        role: "user",
        content,
      });
      setMessages((prev) => [...prev, ...result.items]);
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

  return (
    <div className="flex flex-col h-full">
      <div className="p-3 border-b border-border">
        <AINotConfigured />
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
        <div ref={bottomRef} />
      </div>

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
