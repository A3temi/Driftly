"use client";

import { useState } from "react";
import { PlanTimeline } from "@/components/plan/PlanTimeline";
import { ServicePlanCard } from "@/components/plan/ServicePlanCard";
import { DiskSpaceWarning } from "@/components/plan/DiskSpaceWarning";
import { PlanApprovalBar } from "@/components/plan/PlanApprovalBar";
import { usePhaseNavigation } from "@/hooks/usePhaseNavigation";
import type { MigrationStep } from "@/lib/types";

// Mock plan data
const mockSteps: MigrationStep[] = [
  {
    id: "step-1",
    order: 1,
    serviceId: "svc-4",
    sourceName: "Cloud Storage (media)",
    targetName: "Amazon S3",
    sourceConfig: { bucket: "media-bucket-prod" },
    targetConfig: { bucket: "media-bucket-prod-migrated" },
    transferMethod: "gsutil rsync → aws s3 sync",
    estimatedDurationMinutes: 45,
    rollbackSteps: ["Delete S3 bucket contents", "Revert DNS to original bucket"],
    diskSpaceGb: 120,
    requiresCheckpoint: false,
  },
  {
    id: "step-2",
    order: 2,
    serviceId: "svc-2",
    sourceName: "Cloud SQL (postgres)",
    targetName: "Amazon RDS",
    sourceConfig: { instance: "postgres-main" },
    targetConfig: { instance: "postgres-main-rds" },
    transferMethod: "pg_dump → pg_restore with logical replication",
    estimatedDurationMinutes: 30,
    rollbackSteps: ["Stop replication", "Drop RDS instance", "Reconnect apps to Cloud SQL"],
    diskSpaceGb: 50,
    requiresCheckpoint: true,
  },
  {
    id: "step-3",
    order: 3,
    serviceId: "svc-3",
    sourceName: "Memorystore (redis)",
    targetName: "ElastiCache",
    sourceConfig: { instance: "redis-cache" },
    targetConfig: { cluster: "redis-cache-ec" },
    transferMethod: "RDB export → ElastiCache import",
    estimatedDurationMinutes: 15,
    rollbackSteps: ["Point apps back to Memorystore"],
    diskSpaceGb: null,
    requiresCheckpoint: false,
  },
  {
    id: "step-4",
    order: 4,
    serviceId: "svc-1",
    sourceName: "Compute Engine (api)",
    targetName: "EC2",
    sourceConfig: { instance: "api-server-prod" },
    targetConfig: { instance: "api-server-ec2" },
    transferMethod: "Image export → AMI import + config adaptation",
    estimatedDurationMinutes: 60,
    rollbackSteps: ["Terminate EC2", "Revert load balancer to GCE", "Restore traffic"],
    diskSpaceGb: 80,
    requiresCheckpoint: true,
  },
  {
    id: "step-5",
    order: 5,
    serviceId: "svc-5",
    sourceName: "GKE Cluster",
    targetName: "Amazon EKS",
    sourceConfig: { cluster: "k8s-cluster" },
    targetConfig: { cluster: "k8s-cluster-eks" },
    transferMethod: "Velero backup → EKS restore + manifest adaptation",
    estimatedDurationMinutes: 90,
    rollbackSteps: ["Scale down EKS workloads", "Point DNS to GKE", "Delete EKS cluster"],
    diskSpaceGb: 30,
    requiresCheckpoint: true,
  },
  {
    id: "step-6",
    order: 6,
    serviceId: "svc-7",
    sourceName: "Cloud Functions",
    targetName: "AWS Lambda",
    sourceConfig: { function: "image-processor" },
    targetConfig: { function: "image-processor-lambda" },
    transferMethod: "Code repackage + API Gateway wiring",
    estimatedDurationMinutes: 20,
    rollbackSteps: ["Delete Lambda function", "Re-enable Cloud Function trigger"],
    diskSpaceGb: null,
    requiresCheckpoint: false,
  },
];

const totalDiskSpace = mockSteps.reduce((sum, s) => sum + (s.diskSpaceGb || 0), 0);

export default function PlanPage() {
  const [isApproving, setIsApproving] = useState(false);
  const { advance } = usePhaseNavigation();

  const handleApprove = async () => {
    setIsApproving(true);
    // Simulate approval
    await new Promise((r) => setTimeout(r, 1000));
    setIsApproving(false);
    advance();
  };

  const handleRequestChanges = () => {
    // Focus chat panel for requesting changes
    // In production this would open the chat with a preset prompt
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6 py-4 pb-24">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Migration Plan</h1>
        <p className="mt-1 text-slate-400">
          Review the automated migration plan. Expand steps for details.
        </p>
      </div>

      {/* Timeline */}
      <PlanTimeline steps={mockSteps} />

      {/* Disk space alert */}
      <DiskSpaceWarning totalGb={totalDiskSpace} />

      {/* Step cards */}
      <div className="space-y-3">
        {mockSteps.map((step, i) => (
          <ServicePlanCard key={step.id} step={step} index={i} />
        ))}
      </div>

      {/* Sticky approval bar */}
      <PlanApprovalBar
        onApprove={handleApprove}
        onRequestChanges={handleRequestChanges}
        isApproving={isApproving}
      />
    </div>
  );
}
