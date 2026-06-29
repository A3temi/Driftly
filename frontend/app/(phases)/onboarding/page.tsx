"use client";

import { ConnectionWizard } from "@/components/onboarding/ConnectionWizard";
import { useSessionStore } from "@/store/session-store";
import { usePhaseNavigation } from "@/hooks/usePhaseNavigation";
import type { CloudProvider } from "@/lib/types";

export default function OnboardingPage() {
  const { setSourceCloud } = useSessionStore();
  const { advance } = usePhaseNavigation();

  const handleComplete = (provider: CloudProvider) => {
    setSourceCloud(provider);
    advance();
  };

  return (
    <div className="mx-auto max-w-2xl py-8">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-bold text-slate-100">
          Connect Your Cloud
        </h1>
        <p className="mt-2 text-slate-400">
          Let&apos;s set up your source cloud connection to begin the migration
        </p>
      </div>
      <ConnectionWizard onComplete={handleComplete} />
    </div>
  );
}
