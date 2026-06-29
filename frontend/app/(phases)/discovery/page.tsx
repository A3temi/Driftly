"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Search, ArrowRight, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ProjectList } from "@/components/discovery/ProjectList";
import { ServiceSummary } from "@/components/discovery/ServiceSummary";
import { ServiceCard } from "@/components/discovery/ServiceCard";
import { usePhaseNavigation } from "@/hooks/usePhaseNavigation";
import type { ServiceInfo } from "@/lib/types";

// Mock data for demo
const mockProjects = [
  { id: "1", name: "My Production App", projectId: "prod-app-123456", status: "active" as const },
  { id: "2", name: "Staging Environment", projectId: "staging-env-789012", status: "active" as const },
  { id: "3", name: "Legacy Backend", projectId: "legacy-backend-345", status: "inactive" as const },
];

const mockServices: ServiceInfo[] = [
  { id: "svc-1", name: "api-server-prod", type: "Compute Engine", category: "compute", region: "us-central1", resourceId: "inst-001", status: "active" },
  { id: "svc-2", name: "postgres-main", type: "Cloud SQL", category: "database", region: "us-central1", resourceId: "db-001", status: "active" },
  { id: "svc-3", name: "redis-cache", type: "Memorystore", category: "database", region: "us-central1", resourceId: "redis-001", status: "active" },
  { id: "svc-4", name: "media-bucket", type: "Cloud Storage", category: "storage", region: "us-multi", resourceId: "bucket-001", status: "active" },
  { id: "svc-5", name: "k8s-cluster", type: "GKE", category: "container", region: "us-central1", resourceId: "gke-001", status: "active" },
  { id: "svc-6", name: "api-gateway", type: "Cloud Endpoints", category: "networking", region: "global", resourceId: "ep-001", status: "active" },
  { id: "svc-7", name: "image-processor", type: "Cloud Functions", category: "serverless", region: "us-central1", resourceId: "fn-001", status: "active" },
  { id: "svc-8", name: "logs-bucket", type: "Cloud Storage", category: "storage", region: "us-central1", resourceId: "bucket-002", status: "active" },
  { id: "svc-9", name: "worker-pool", type: "Compute Engine", category: "compute", region: "us-east1", resourceId: "inst-002", status: "active" },
  { id: "svc-10", name: "cdn-frontend", type: "Cloud CDN", category: "networking", region: "global", resourceId: "cdn-001", status: "active" },
];

export default function DiscoveryPage() {
  const [selectedProject, setSelectedProject] = useState<string | null>(null);
  const [isScanning, setIsScanning] = useState(false);
  const [discovered, setDiscovered] = useState(false);
  const { advance } = usePhaseNavigation();

  const handleScan = async () => {
    setIsScanning(true);
    await new Promise((r) => setTimeout(r, 2000));
    setIsScanning(false);
    setDiscovered(true);
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6 py-4">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Service Discovery</h1>
        <p className="mt-1 text-slate-400">
          Select a project and scan for cloud services
        </p>
      </div>

      {/* Project selection */}
      <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6">
        <ProjectList
          projects={mockProjects}
          selectedId={selectedProject}
          onSelect={setSelectedProject}
        />
        {selectedProject && !discovered && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-4 flex justify-end"
          >
            <Button onClick={handleScan} disabled={isScanning} className="gap-2">
              {isScanning ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Scanning...
                </>
              ) : (
                <>
                  <Search className="h-4 w-4" />
                  Scan Services
                </>
              )}
            </Button>
          </motion.div>
        )}
      </div>

      {/* Results */}
      {discovered && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          {/* Summary */}
          <div>
            <h2 className="mb-3 text-lg font-semibold text-slate-100">
              Discovered {mockServices.length} Services
            </h2>
            <ServiceSummary services={mockServices} />
          </div>

          {/* Service list */}
          <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6">
            <h3 className="mb-4 text-base font-semibold text-slate-100">
              All Services
            </h3>
            <div className="space-y-2">
              {mockServices.map((service, i) => (
                <ServiceCard key={service.id} service={service} index={i} />
              ))}
            </div>
          </div>

          {/* Continue */}
          <div className="flex justify-end">
            <Button onClick={advance} size="lg" className="gap-2">
              Continue to Cost Analysis <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </motion.div>
      )}
    </div>
  );
}
