import type { MessageResponse } from "@/lib/types";
import { format } from "date-fns";
import { clsx } from "clsx";

interface MessageBubbleProps {
  message: MessageResponse;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";
  return (
    <div
      className={clsx(
        "flex flex-col gap-1",
        isUser ? "items-end" : "items-start"
      )}
    >
      <div
        className={clsx(
          "max-w-[85%] rounded-lg px-3 py-2 text-sm",
          isUser
            ? "bg-accent text-white"
            : "bg-surface border border-border text-text-primary"
        )}
      >
        {message.content}
      </div>
      <span className="text-xs text-text-secondary">
        {isUser ? "You" : "Assistant"} ·{" "}
        {format(new Date(message.created_at), "HH:mm")}
      </span>
    </div>
  );
}
