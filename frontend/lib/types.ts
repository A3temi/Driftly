/**
 * Shared TypeScript types for the Driftly frontend.
 * These mirror the backend Pydantic models in backend/agent/shared/models.py.
 */

// --- Enums ---

export type CloudProvider = "gcp" | "aws" | "alibaba";

export type Phase =
  | "onboarding"
  | "discovery"
  | "cost"
  | "infrastructure"
  | "plan"
  | "execution"
  | "report";

export type CLIStatus =
  | "not_checked"
  | "installed"
  | "not_found"
  | "authenticated"
  | "auth_failed"
  | "network_error";

export type ServiceCategory =
  | "compute"
  | "storage"
  | "database"
  | "networking"
  | "serverless"
  | "container";

export type ServiceStatus = "active" | "inactive" | "degraded" | "unknown";

export type RelationshipType = "network" | "data_flow" | "authentication";

export type MigrationStatus = "migrated" | "skipped" | "failed";

export type DeactivationStatus =
  | "pending"
  | "deactivated"
  | "deferred"
  | "failed";

// --- Models ---

export interface ConnectionStatus {
  provider: CloudProvider;
  identity: string;
  lastVerified: string; // ISO datetime
  status: CLIStatus;
}

export interface ServiceInfo {
  id: string;
  name: string;
  type: string;
  category: ServiceCategory;
  region: string;
  resourceId: string;
  status: ServiceStatus;
  size?: string | null;
}

export interface ServicePricing {
  serviceName: string;
  provider: CloudProvider;
  billingUnit: string;
  unitPrice: number;
  regions: string[];
  pricingTiers: Record<string, unknown>[];
}

export interface EquivalencyResult {
  sourceService: string;
  sourceProvider: CloudProvider;
  targetService: string;
  targetProvider: CloudProvider;
  compatibilityNote?: string | null;
  unsupportedCapabilities: string[];
}

export interface CostComparison {
  serviceId: string;
  sourceService: string;
  targetService: string;
  currentMonthlyCost: number;
  projectedMonthlyCost: number;
  savingsAmount: number;
  savingsPercent: number;
  isMapped: boolean;
}

export interface CostReport {
  totalCurrent: number;
  totalProjected: number;
  totalSavings: number;
  totalSavingsPercent: number;
  perService: CostComparison[];
  unmappedServices: string[];
  currency: string;
  billingPeriodDays: number;
}

export interface ServiceNode {
  id: string;
  name: string;
  serviceType: string;
  category: ServiceCategory;
  region: string;
  size?: string | null;
  status: ServiceStatus;
}

export interface DependencyEdge {
  id: string;
  sourceId: string;
  targetId: string;
  relationshipType: RelationshipType;
  metadata?: Record<string, unknown> | null;
}

export interface GraphData {
  nodes: ServiceNode[];
  edges: DependencyEdge[];
}

export interface MigrationStep {
  id: string;
  order: number;
  serviceId: string;
  sourceName: string;
  targetName: string;
  sourceConfig: Record<string, unknown>;
  targetConfig: Record<string, unknown>;
  transferMethod: string;
  estimatedDurationMinutes: number;
  rollbackSteps: string[];
  diskSpaceGb?: number | null;
  requiresCheckpoint: boolean;
}

export interface MigrationPlan {
  id: string;
  sessionId: string;
  services: MigrationStep[];
  totalEstimatedDurationMinutes: number;
  totalDiskSpaceGb: number;
  generatedAt: string; // ISO datetime
  approvedAt?: string | null; // ISO datetime
  isValid: boolean;
}

export interface StepResult {
  stepId: string;
  status: string;
  startedAt?: string | null; // ISO datetime
  completedAt?: string | null; // ISO datetime
  progressPercent?: number | null;
  errorMessage?: string | null;
  rollbackStatus?: string | null;
}

export interface CheckpointRequest {
  id: string;
  stepId: string;
  actionName: string;
  affectedResources: string[];
  estimatedImpact: string;
  isReversible: boolean;
  createdAt: string; // ISO datetime
  respondedAt?: string | null; // ISO datetime
  response?: string | null;
}

export interface ServiceReport {
  serviceId: string;
  sourceName: string;
  targetName?: string | null;
  status: MigrationStatus;
  targetResourceId?: string | null;
  failureReason?: string | null;
  skipReason?: string | null;
  manualSteps?: string[] | null;
  deactivationStatus: DeactivationStatus;
}

export interface Report {
  sessionId: string;
  services: ServiceReport[];
  totalDurationMinutes: number;
  completedAt: string; // ISO datetime
  migratedCount: number;
  skippedCount: number;
  failedCount: number;
}
