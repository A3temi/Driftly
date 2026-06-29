"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { ProgressTracker } from "@/components/execution/ProgressTracker";
import { StepTimeline, type TimelineStep } from "@/components/execution/StepTimeline";
import { CurrentStep } from "@/components/execution/CurrentStep";
import { RollbackAlert } from "@/components/execution/RollbackAlert";
import { usePhaseNavigation } from "@/hooks/usePhaseNavigation";
import { Button } from "@/components/ui/button";
import { ArrowRight } from "lucide-react";

// Simulated steps for demo
const initialSteps: TimelineStep[] = [
  { id: "s1", name: "Migrate Cloud Storage → S3", status: "completed", duration: "42m" },
  { id: "s2", name: "Migrate Cloud SQL → RDS", status: "completed", duration: "28m" },
  { id: "s3", name: "Migrate Memorystore → ElastiCache", status: "running" },
  { id: "s4", name: "Migrate Compute Engine → EC2", status: "pending" },
  { id: "s5", name: "Migrate GKE → EKS", status: "pending" },
  { id: "s6", name: "Migrate Cloud Functions → Lambda", status: "pending" },
];

export default function ExecutionPage() {
  const [steps, setSteps] = useState(initialSteps);
  const [overallProgress, setOverallProgress] = useState(38);
  const [currentStepProgress, setCurrentStepProgress] = useState(45);
  const [showRollback, setShowRollback] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  const { advance } = usePhaseNavigation();

  // Simulate progress animation
  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStepProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          return 100;
        }
        return prev + Math.random() * 3;
      });
      setOverallProgress((prev) => {
        if (prev >= 100) return 100;
        return prev + Math.random() * 0.5;
      });
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  // Complete after a while (demo only)
  useEffect(() => {
    const timeout = setTimeout(() => {
      setIsComplete(true);
      setOverallProgress(100);
      setSteps((prev) =>
        prev.map((s) => ({ ...s, status: "completed" as const, duration: s.duration || "15m" }))
      );
    }, 15000);

    return () => clearTimeout(timeout);
  }, []);

  // Show rollback demo after 8 seconds
  useEffect(() => {
    const timeout = setTimeout(() => {
      if (!isComplete) setShowRollback(true);
    }, 8000);
    return () => clearTimeout(timeout);
  }, [isComplete]);

  const activeStep = steps.find((s) => s.status === "running");

  return (
    <div className="mx-auto max-w-4xl space-y-6 py-4">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">
          {isComplete ? "Migration Complete" : "Executing Migration"}
        </h1>
        <p className="mt-1 text-slate-400">
          {isComplete
            ? "All migration steps have completed successfully"
            : "Live progress of migration steps"}
        </p>
      </div>

      {/* Overall Progress */}
      <ProgressTracker
        percent={overallProgress}
        elapsedMinutes={isComplete ? 260 : 85}
        estimatedTotalMinutes={260}
        completedSteps={steps.filter((s) => s.status === "completed").length}
        totalSteps={steps.length}
      />

      {/* Rollback alert */}
      {showRollback && !isComplete && (
        <RollbackAlert
          stepName="Memorystore → ElastiCache"
          reason="Connection timeout during RDB import. Automatic rollback initiated."
          onDismiss={() => setShowRollback(false)}
        />
      )}

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Timeline - left */}
        <div className="lg:col-span-2">
          <StepTimeline steps={steps} activeStepId={activeStep?.id} />
        </div>

        {/* Current step detail - right */}
        <div className="lg:col-span-3">
          {activeStep && !isComplete && (
            <CurrentStep
              stepName={activeStep.name}
              sourceName="Memorystore"
              targetName="ElastiCache"
              progress={currentStepProgress}
              statusMessage="Importing RDB snapshot..."
            />
          )}
          {isComplete && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex flex-col items-center gap-4 rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-8 text-center"
            >
              <div className="flex h-16 w-16 items-center justify-center rounded-full bg-emerald-500/20">
                <motion.span
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ type: "spring", damping: 8 }}
                  className="text-3xl"
                >
                  ✓
                </motion.span>
              </div>
              <p className="text-lg font-semibold text-emerald-200">
                All steps completed
              </p>
              <Button onClick={advance} className="gap-2">
                View Report <ArrowRight className="h-4 w-4" />
              </Button>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
