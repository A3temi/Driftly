"use client";

import { ReactNode } from "react";

/**
 * Global providers wrapper for the application.
 * Wraps children with any context providers needed at the root level.
 * WebSocket initialization happens in the phases layout, not here.
 */
export function Providers({ children }: { children: ReactNode }) {
  return <>{children}</>;
}
