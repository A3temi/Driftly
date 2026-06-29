"use client";

import { motion } from "framer-motion";
import { Clock, Calendar } from "lucide-react";
import { ReportSummary } from "@/components/report/ReportSummary";
import { ServiceStatusList } from "@/components/report/ServiceStatusList";
import { ManualStepsCard } from "@/components/report/ManualStepsCard";
import { ExportButton } from "@/components/report/ExportButton";
import { formatDuration } from "@/lib/utils";
import type { ServiceReport } from "@/lib/types";

// Mock report data
const mockServices: ServiceReport[] = [
  { serviceId: "svc-1", sourceName: "Compute Engine (api)", targetName: "EC2", status: "migrated", targetResourceId: "i-0abc123", deactivationStatus: "deactivated" },
  { serviceId: "svc-2", sourceName: "Cloud SQL (postgres)", targetName: "RDS", status: "migrated", targetResourceId: "db-xyz789", deactivationStatus: "deactivated" },
  { serviceId: "svc-3", sourceName: "Memorystore (redis)", targetName: "ElastiCache", status: "migrated", targetResourceId: "redis-001", deactivationStatus: "deactivated" },
  { serviceId: "svc-4", sourceName: "Cloud Storage (media)", targetName: "S3", status: "migrated", targetResourceId: "media-bucket", deactivationStatus: "deactivated" },
  { serviceId: "svc-5", sourceName: "GKE Cluster", targetName: "EKS", status: "migrated", targetResourceId: "eks-cluster", deactivationStatus: "pending" },
  { serviceId: "svc-6", sourceName: "Cloud Endpoints", targetName: "API Gateway", status: "migrated", targetResourceId: "apigw-001", deactivationStatus: "deactivated" },
  { serviceId: "svc-7", sourceName: "Cloud Functions", targetName: "Lambda", status: "migrated", targetResourceId: "fn-image", deactivationStatus: "deactivated" },
  { serviceId: "svc-8", sourceName: "Pub/Sub Topics", status: "skipped", skipReason: "No direct equivalent; manual setup required", deactivationStatus: "deferred" },
  { serviceId: "svc-9", sourceName: "Dataflow Pipeline", status: "skipped", skipReason: "Complex custom operators need manual rewrite", deactivationStatus: "deferred" },
  { serviceId: "svc-10", sourceName: "Compute Engine (workers)", targetName: "EC2 (workers)", status: "failed", failureReason: "Timeout during image export (retryable)", deactivationStatus: "pending" },
];

const mockManualSteps = [
  {
    serviceName: "Pub/Sub Topics",
    steps: [
      "Create SNS topics matching your Pub/Sub topic structure",
      "Update subscriber endpoints to use SNS/SQS",
      "Migrate dead-letter configurations",
      "Test message delivery with a sample payload",
      "Switch production publishers to new endpoints",
    ],
  },
  {
    serviceName: "Dataflow Pipeline",
    steps: [
      "Refactor Apache Beam pipeline for AWS Kinesis Data Analytics or EMR",
      "Update I/O connectors from GCS to S3",
      "Rewrite custom DoFn operators for target runtime",
      "Deploy and validate with test data stream",
      "Cutover production data ingestion",
    ],
  },
];

export default function ReportPage() {
  const migratedCount = mockServices.filter((s) => s.status === "migrated").length;
  const skippedCount = mockServices.filter((s) => s.status === "skipped").length;
  const failedCount = mockServices.filter((s) => s.status === "failed").length;

  const handleExport = async (format: "json" | "pdf") => {
    // Simulate export
    await new Promise((r) => setTimeout(r, 1500));
    // In production, this would download the file
    console.log(`Exporting report as ${format}`);
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-100">Migration Report</h1>
          <p className="mt-1 text-slate-400">
            Summary of the completed migration
          </p>
        </div>
        <ExportButton onExport={handleExport} />
      </div>

      {/* Metadata */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="flex flex-wrap items-center gap-6 text-sm text-slate-400"
      >
        <div className="flex items-center gap-1.5">
          <Clock className="h-4 w-4" />
          <span>Total duration: {formatDuration(260)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <Calendar className="h-4 w-4" />
          <span>Completed: {new Date().toLocaleDateString()}</span>
        </div>
      </motion.div>

      {/* Summary cards */}
      <ReportSummary
        migrated={migratedCount}
        skipped={skippedCount}
        failed={failedCount}
      />

      {/* Service list */}
      <ServiceStatusList services={mockServices} />

      {/* Manual steps */}
      <ManualStepsCard manualSteps={mockManualSteps} />
    </div>
  );
}
