"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight, ArrowLeft, CheckCircle2, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ProviderSelector } from "./ProviderSelector";
import { CLIStatusCard } from "./CLIStatusCard";
import type { CloudProvider, CLIStatus } from "@/lib/types";

type WizardStep = "select" | "install" | "auth" | "ready";

interface ConnectionWizardProps {
  onComplete: (provider: CloudProvider) => void;
}

export function ConnectionWizard({ onComplete }: ConnectionWizardProps) {
  const [step, setStep] = useState<WizardStep>("select");
  const [provider, setProvider] = useState<CloudProvider | null>(null);
  const [cliInstalled, setCliInstalled] = useState<CLIStatus>("not_checked");
  const [cliAuthenticated, setCliAuthenticated] = useState<CLIStatus>("not_checked");
  const [isChecking, setIsChecking] = useState(false);

  const providerName = provider === "gcp" ? "gcloud" : provider === "aws" ? "aws-cli" : "";

  const handleCheckInstall = async () => {
    setIsChecking(true);
    // Simulate CLI check (will be wired to backend later)
    await new Promise((r) => setTimeout(r, 1500));
    setCliInstalled("installed");
    setIsChecking(false);
    setStep("auth");
  };

  const handleCheckAuth = async () => {
    setIsChecking(true);
    // Simulate auth check
    await new Promise((r) => setTimeout(r, 1500));
    setCliAuthenticated("authenticated");
    setIsChecking(false);
    setStep("ready");
  };

  const handleProviderSelect = (p: CloudProvider) => {
    setProvider(p);
  };

  const canContinueFromSelect = provider !== null;

  const steps: { key: WizardStep; label: string }[] = [
    { key: "select", label: "Select Provider" },
    { key: "install", label: "CLI Check" },
    { key: "auth", label: "Auth Check" },
    { key: "ready", label: "Ready" },
  ];

  const currentStepIndex = steps.findIndex((s) => s.key === step);

  return (
    <div className="space-y-6">
      {/* Step indicators */}
      <div className="flex items-center justify-center gap-2">
        {steps.map((s, i) => (
          <div key={s.key} className="flex items-center gap-2">
            <div
              className={`flex h-8 w-8 items-center justify-center rounded-full text-xs font-medium ${
                i < currentStepIndex
                  ? "bg-emerald-500 text-white"
                  : i === currentStepIndex
                  ? "bg-sky-500 text-white"
                  : "bg-slate-700 text-slate-400"
              }`}
            >
              {i < currentStepIndex ? (
                <CheckCircle2 className="h-4 w-4" />
              ) : (
                i + 1
              )}
            </div>
            {i < steps.length - 1 && (
              <div
                className={`h-0.5 w-8 rounded ${
                  i < currentStepIndex ? "bg-emerald-500" : "bg-slate-700"
                }`}
              />
            )}
          </div>
        ))}
      </div>

      {/* Step content */}
      <AnimatePresence mode="wait">
        {step === "select" && (
          <motion.div
            key="select"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <h2 className="text-xl font-semibold text-slate-100">
                Choose your source cloud
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                Select the cloud provider you want to migrate from
              </p>
            </div>
            <ProviderSelector selected={provider} onSelect={handleProviderSelect} />
            <div className="flex justify-end">
              <Button
                onClick={() => setStep("install")}
                disabled={!canContinueFromSelect}
                className="gap-2"
              >
                Continue <ArrowRight className="h-4 w-4" />
              </Button>
            </div>
          </motion.div>
        )}

        {step === "install" && (
          <motion.div
            key="install"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <h2 className="text-xl font-semibold text-slate-100">
                Verify CLI Installation
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                We need <code className="rounded bg-slate-700 px-1.5 py-0.5 text-sky-300">{providerName}</code> to scan your infrastructure
              </p>
            </div>
            <CLIStatusCard
              cliInstalled={cliInstalled}
              cliAuthenticated={cliAuthenticated}
              providerName={providerName}
              onCheckInstall={handleCheckInstall}
              onCheckAuth={handleCheckAuth}
              isChecking={isChecking}
            />
            <div className="flex justify-between">
              <Button variant="ghost" onClick={() => setStep("select")} className="gap-2">
                <ArrowLeft className="h-4 w-4" /> Back
              </Button>
            </div>
          </motion.div>
        )}

        {step === "auth" && (
          <motion.div
            key="auth"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <h2 className="text-xl font-semibold text-slate-100">
                Verify Authentication
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                Checking your cloud credentials
              </p>
            </div>
            <CLIStatusCard
              cliInstalled={cliInstalled}
              cliAuthenticated={cliAuthenticated}
              providerName={providerName}
              onCheckInstall={handleCheckInstall}
              onCheckAuth={handleCheckAuth}
              isChecking={isChecking}
            />
            <div className="flex justify-between">
              <Button variant="ghost" onClick={() => setStep("install")} className="gap-2">
                <ArrowLeft className="h-4 w-4" /> Back
              </Button>
            </div>
          </motion.div>
        )}

        {step === "ready" && (
          <motion.div
            key="ready"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="space-y-6 text-center"
          >
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", damping: 10 }}
              className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-emerald-500/20"
            >
              <CheckCircle2 className="h-10 w-10 text-emerald-400" />
            </motion.div>
            <div>
              <h2 className="text-xl font-semibold text-slate-100">
                Connected Successfully
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                Ready to discover your {provider?.toUpperCase()} infrastructure
              </p>
            </div>
            <Button
              size="lg"
              onClick={() => provider && onComplete(provider)}
              className="gap-2"
            >
              Start Discovery <ArrowRight className="h-4 w-4" />
            </Button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
