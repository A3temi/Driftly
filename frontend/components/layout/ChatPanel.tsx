"use client";

import { useRef, useEffect } from "react";
import { useChatStore, type ChatMessage as ChatMessageType } from "@/store/chat-store";
import { wsClient } from "@/lib/ws-client";
import { MessageSquare } from "lucide-react";
import { ChatMessage } from "./ChatMessage";
import { ChatInput } from "./ChatInput";
import { CheckpointDialog } from "./CheckpointDialog";

export function ChatPanel() {
  const { messages, isProcessing, addMessage } = useChatStore();
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    const el = scrollRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages]);

  const handleSend = (content: string) => {
    const userMsg: ChatMessageType = {
      id: crypto.randomUUID(),
      role: "user",
      content,
      timestamp: new Date().toISOString(),
      type: "text",
    };
    addMessage(userMsg);
    wsClient.send({ type: "chat", content });
  };

  return (
    <>
      <aside className="flex h-full w-[380px] flex-col border-l border-border bg-card">
        {/* Header */}
        <div className="flex items-center gap-2 border-b border-border px-4 py-3">
          <MessageSquare className="h-4 w-4 text-blue-500" />
          <h2 className="text-sm font-semibold text-foreground">Assistant</h2>
          {isProcessing && (
            <span className="ml-auto flex items-center gap-1 text-xs text-muted-foreground">
              <span className="h-1.5 w-1.5 rounded-full bg-blue-500 animate-pulse" />
              Thinking...
            </span>
          )}
        </div>

        {/* Messages */}
        <div
          ref={scrollRef}
          className="flex-1 overflow-y-auto py-3"
          role="log"
          aria-label="Chat messages"
          aria-live="polite"
        >
          {messages.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center px-6 text-center">
              <MessageSquare className="mb-3 h-8 w-8 text-muted-foreground/40" />
              <p className="text-sm text-muted-foreground">
                Ask questions or get guidance at any step of the migration.
              </p>
            </div>
          ) : (
            <div className="space-y-1">
              {messages.map((msg) => (
                <ChatMessage key={msg.id} message={msg} />
              ))}
            </div>
          )}
        </div>

        {/* Input */}
        <ChatInput onSend={handleSend} disabled={isProcessing} />
      </aside>

      {/* Checkpoint overlay */}
      <CheckpointDialog />
    </>
  );
}
