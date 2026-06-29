"use client";

import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { CostOverview } from "@/components/cost/CostOverview";
import { CostChart } from "@/components/cost/CostChart";
import { ServiceCostTable } from "@/components/cost/ServiceCostTable";
import { UnmappedBanner } from "@/components/cost/UnmappedBanner";
import { usePhaseNavigation } from "@/hooks/usePhaseNavigation";
import type { CostComparison } from "@/lib/types";

// Mock cost data
const mockCostData: CostComparison[] = [
  { serviceId: "svc-1", sourceService: "Compute Engine", targetService: "EC2", currentMonthlyCost: 850, projectedMonthlyCost: 620, savingsAmount: 230, savingsPercent: 27, isMapped: true },
  { serviceId: "svc-2", sourceService: "Cloud SQL", targetService: "RDS", currentMonthlyCost: 420, projectedMonthlyCost: 280, savingsAmount: 140, savingsPercent: 33, isMapped: true },
  { serviceId: "svc-3", sourceService: "Memorystore", targetService: "ElastiCache", currentMonthlyCost: 180, projectedMonthlyCost: 120, savingsAmount: 60, savingsPercent: 33, isMapped: true },
  { serviceId: "svc-4", sourceService: "Cloud Storage", targetService: "S3", currentMonthlyCost: 320, projectedMonthlyCost: 180, savingsAmount: 140, savingsPercent: 44, isMapped: true },
  { serviceId: "svc-5", sourceService: "GKE", targetService: "EKS", currentMonthlyCost: 950, projectedMonthlyCost: 650, savingsAmount: 300, savingsPercent: 32, isMapped: true },
  { serviceId: "svc-6", sourceService: "Cloud Endpoints", targetService: "API Gateway", currentMonthlyCost: 90, projectedMonthlyCost: 45, savingsAmount: 45, savingsPercent: 50, isMapped: true },
  { serviceId: "svc-7", sourceService: "Cloud Functions", targetService: "Lambda", currentMonthlyCost: 65, projectedMonthlyCost: 40, savingsAmount: 25, savingsPercent: 38, isMapped: true },
  { serviceId: "svc-8", sourceService: "Cloud Storage (logs)", targetService: "S3", currentMonthlyCost: 45, projectedMonthlyCost: 30, savingsAmount: 15, savingsPercent: 33, isMapped: true },
  { serviceId: "svc-9", sourceService: "Compute Engine (workers)", targetService: "EC2", currentMonthlyCost: 620, projectedMonthlyCost: 400, savingsAmount: 220, savingsPercent: 35, isMapped: true },
  { serviceId: "svc-10", sourceService: "Cloud CDN", targetService: "CloudFront", currentMonthlyCost: 130, projectedMonthlyCost: 58, savingsAmount: 72, savingsPercent: 55, isMapped: true },
];

const totalCurrent = mockCostData.reduce((s, d) => s + d.currentMonthlyCost, 0);
const totalProjected = mockCostData.reduce((s, d) => s + d.projectedMonthlyCost, 0);
const totalSavings = totalCurrent - totalProjected;
const totalSavingsPercent = (totalSavings / totalCurrent) * 100;

const unmappedServices = ["Pub/Sub (custom topics)", "Dataflow pipelines"];

export default function CostPage() {
  const { advance } = usePhaseNavigation();

  return (
    <div className="mx-auto max-w-6xl space-y-6 py-4">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Cost Analysis</h1>
        <p className="mt-1 text-slate-400">
          Compare current costs with projected target cloud pricing
        </p>
      </div>

      {/* Savings Banner */}
      <CostOverview
        totalCurrent={totalCurrent}
        totalProjected={totalProjected}
        totalSavings={totalSavings}
        totalSavingsPercent={totalSavingsPercent}
      />

      {/* Unmapped Warning */}
      <UnmappedBanner services={unmappedServices} />

      {/* Chart */}
      <CostChart data={mockCostData} />

      {/* Table */}
      <ServiceCostTable data={mockCostData} />

      {/* Continue */}
      <div className="flex justify-end">
        <Button onClick={advance} size="lg" className="gap-2">
          Continue to Infrastructure Map <ArrowRight className="h-4 w-4" />
        </Button>
      </div>
    </div>
  );
}
