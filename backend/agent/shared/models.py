"""Pydantic data models for the Driftly agent workflow."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class CloudProvider(str, Enum):
    GCP = "gcp"
    AWS = "aws"
    ALIBABA = "alibaba"


class Phase(str, Enum):
    ONBOARDING = "onboarding"
    DISCOVERY = "discovery"
    COST_ANALYSIS = "cost"
    INFRASTRUCTURE = "infrastructure"
    PLAN_REVIEW = "plan"
    EXECUTION = "execution"
    REPORT = "report"


class CLIStatus(str, Enum):
    NOT_CHECKED = "not_checked"
    INSTALLED = "installed"
    NOT_FOUND = "not_found"
    AUTHENTICATED = "authenticated"
    AUTH_FAILED = "auth_failed"
    NETWORK_ERROR = "network_error"


class ServiceCategory(str, Enum):
    COMPUTE = "compute"
    STORAGE = "storage"
    DATABASE = "database"
    NETWORKING = "networking"
    SERVERLESS = "serverless"
    CONTAINER = "container"


class ServiceStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


class RelationshipType(str, Enum):
    NETWORK = "network"
    DATA_FLOW = "data_flow"
    AUTHENTICATION = "authentication"


class MigrationStatus(str, Enum):
    MIGRATED = "migrated"
    SKIPPED = "skipped"
    FAILED = "failed"


class DeactivationStatus(str, Enum):
    PENDING = "pending"
    DEACTIVATED = "deactivated"
    DEFERRED = "deferred"
    FAILED = "failed"


class ConnectionStatus(BaseModel):
    provider: CloudProvider
    identity: str
    last_verified: datetime
    status: CLIStatus


class ServiceInfo(BaseModel):
    id: str
    name: str
    type: str
    category: ServiceCategory
    region: str
    resource_id: str
    status: ServiceStatus
    size: Optional[str] = None


class ServicePricing(BaseModel):
    service_name: str
    provider: CloudProvider
    billing_unit: str
    unit_price: float
    regions: list[str]
    pricing_tiers: list[dict]


class EquivalencyResult(BaseModel):
    source_service: str
    source_provider: CloudProvider
    target_service: str
    target_provider: CloudProvider = CloudProvider.ALIBABA
    compatibility_note: Optional[str] = None
    unsupported_capabilities: list[str] = Field(default_factory=list)


class CostComparison(BaseModel):
    service_id: str
    source_service: str
    target_service: str
    current_monthly_cost: float
    projected_monthly_cost: float
    savings_amount: float
    savings_percent: float
    is_mapped: bool = True


class CostReport(BaseModel):
    total_current: float
    total_projected: float
    total_savings: float
    total_savings_percent: float
    per_service: list[CostComparison]
    unmapped_services: list[str]
    currency: str = "USD"
    billing_period_days: int = 30


class ServiceNode(BaseModel):
    id: str
    name: str
    service_type: str
    category: ServiceCategory
    region: str
    size: Optional[str] = None
    status: ServiceStatus


class DependencyEdge(BaseModel):
    id: str
    source_id: str
    target_id: str
    relationship_type: RelationshipType
    metadata: Optional[dict] = None


class GraphData(BaseModel):
    nodes: list[ServiceNode]
    edges: list[DependencyEdge]


class MigrationStep(BaseModel):
    id: str
    order: int
    service_id: str
    source_name: str
    target_name: str
    source_config: dict
    target_config: dict
    transfer_method: str
    estimated_duration_minutes: int
    rollback_steps: list[str]
    disk_space_gb: Optional[float] = None
    requires_checkpoint: bool = False


class MigrationPlan(BaseModel):
    id: str
    session_id: str
    services: list[MigrationStep]
    total_estimated_duration_minutes: int
    total_disk_space_gb: float
    generated_at: datetime
    approved_at: Optional[datetime] = None
    is_valid: bool = True


class StepResult(BaseModel):
    step_id: str
    status: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    progress_percent: Optional[float] = None
    error_message: Optional[str] = None
    rollback_status: Optional[str] = None


class CheckpointRequest(BaseModel):
    id: str
    step_id: str
    action_name: str
    affected_resources: list[str]
    estimated_impact: str
    is_reversible: bool
    created_at: datetime
    responded_at: Optional[datetime] = None
    response: Optional[str] = None


class ServiceReport(BaseModel):
    service_id: str
    source_name: str
    target_name: Optional[str] = None
    status: MigrationStatus
    target_resource_id: Optional[str] = None
    failure_reason: Optional[str] = None
    skip_reason: Optional[str] = None
    manual_steps: Optional[list[str]] = None
    deactivation_status: DeactivationStatus = DeactivationStatus.PENDING


class Report(BaseModel):
    session_id: str
    services: list[ServiceReport]
    total_duration_minutes: int
    completed_at: datetime
    migrated_count: int
    skipped_count: int
    failed_count: int
