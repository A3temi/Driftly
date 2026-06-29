"use client";

import { PhaseStepper } from "@/components/layout/PhaseStepper";
import { ChatPanel } from "@/components/layout/ChatPanel";

export default function PhasesLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex h-screen flex-col">
      {/* Phase Stepper - top navigation */}
      <header className="shrink-0 border-b border-border bg-background px-4 py-3">
        <PhaseStepper />
      </header>

      {/* Content + Chat Panel */}
      <div className="flex flex-1 overflow-hidden">
        {/* Main content area */}
        <main className="flex-1 overflow-y-auto p-6">{children}</main>

        {/* Chat Panel - right sidebar */}
        <ChatPanel />
      </div>
    </div>
  );
}
