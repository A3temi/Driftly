// ============================================================
// Cost Knowledge Graph (CKG) — Service Equivalency Mappings
// ============================================================
// Creates EQUIVALENT_TO relationships between GCP/AWS services
// and their Alibaba Cloud counterparts.
// Each relationship has:
//   - compatibility_score: 0.0-1.0 (how similar the services are)
//   - unsupported_features: list of features not available on target
//   - notes: migration-relevant information

// ─── Compute Equivalencies ──────────────────────────────────

// GCP Compute Engine → Alibaba ECS
MATCH (src:Service {provider: 'gcp', name: 'Compute Engine'})
MATCH (tgt:Service {provider: 'alibaba', name: 'ECS'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.95,
  unsupported_features: ['sole-tenant nodes', 'nested virtualization'],
  notes: 'Direct VM-to-VM migration. Instance type mapping required.'
}]->(tgt);

// AWS EC2 → Alibaba ECS
MATCH (src:Service {provider: 'aws', name: 'EC2'})
MATCH (tgt:Service {provider: 'alibaba', name: 'ECS'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.95,
  unsupported_features: ['mac instances', 'bare metal (some types)'],
  notes: 'Direct VM migration. AMI images need conversion to Alibaba format.'
}]->(tgt);

// ─── Container Equivalencies ────────────────────────────────

// GCP GKE → Alibaba ACK
MATCH (src:Service {provider: 'gcp', name: 'GKE'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Container Service (ACK)'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['Autopilot mode', 'GKE Sandbox'],
  notes: 'Kubernetes workloads portable via YAML manifests. Ingress controller may differ.'
}]->(tgt);

// AWS EKS → Alibaba ACK
MATCH (src:Service {provider: 'aws', name: 'EKS'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Container Service (ACK)'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['Fargate profiles', 'EKS Anywhere'],
  notes: 'Standard K8s workloads migrate directly. IAM roles for service accounts need remapping.'
}]->(tgt);

// AWS ECS → Alibaba Elastic Container Instance
MATCH (src:Service {provider: 'aws', name: 'ECS'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Elastic Container Instance'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.80,
  unsupported_features: ['ECS Exec', 'capacity providers', 'EC2 launch type'],
  notes: 'Fargate tasks map to ECI. EC2 launch type tasks require ACK migration instead.'
}]->(tgt);

// ─── Serverless Equivalencies ───────────────────────────────

// GCP Cloud Run → Alibaba Elastic Container Instance
MATCH (src:Service {provider: 'gcp', name: 'Cloud Run'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Elastic Container Instance'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['automatic traffic splitting', 'domain mapping'],
  notes: 'Container-based workloads migrate well. URL routing needs manual setup.'
}]->(tgt);

// GCP Cloud Functions → Alibaba Function Compute
MATCH (src:Service {provider: 'gcp', name: 'Cloud Functions'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Function Compute'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['Cloud Functions v2 eventing', 'GCP-specific triggers'],
  notes: 'Function code usually portable. Triggers need remapping to Alibaba event sources.'
}]->(tgt);

// AWS Lambda → Alibaba Function Compute
MATCH (src:Service {provider: 'aws', name: 'Lambda'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Function Compute'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['Lambda@Edge', 'Lambda Layers', 'Provisioned Concurrency'],
  notes: 'Core function code portable. AWS SDK calls and IAM need refactoring.'
}]->(tgt);

// ─── Storage Equivalencies ──────────────────────────────────

// GCP Cloud Storage → Alibaba OSS
MATCH (src:Service {provider: 'gcp', name: 'Cloud Storage'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Object Storage Service (OSS)'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.95,
  unsupported_features: ['signed URL policy differences'],
  notes: 'S3-compatible API available. Storage classes map directly. Bulk transfer via ossutil.'
}]->(tgt);

// AWS S3 → Alibaba OSS
MATCH (src:Service {provider: 'aws', name: 'S3'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Object Storage Service (OSS)'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.95,
  unsupported_features: ['S3 Object Lock governance mode', 'S3 Access Points'],
  notes: 'OSS is S3-compatible. Lifecycle policies map directly. Use ossimport for bulk transfer.'
}]->(tgt);

// GCP Filestore → Alibaba NAS
MATCH (src:Service {provider: 'gcp', name: 'Filestore'})
MATCH (tgt:Service {provider: 'alibaba', name: 'NAS'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['multi-share instances'],
  notes: 'NFS protocol compatible. Performance tiers available. Data transfer via rsync.'
}]->(tgt);

// AWS EFS → Alibaba NAS
MATCH (src:Service {provider: 'aws', name: 'EFS'})
MATCH (tgt:Service {provider: 'alibaba', name: 'NAS'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['EFS replication'],
  notes: 'Both NFS-based. Throughput modes differ. Data migration via DataWorks or rsync.'
}]->(tgt);

// ─── Database Equivalencies ─────────────────────────────────

// GCP Cloud SQL → Alibaba ApsaraDB RDS
MATCH (src:Service {provider: 'gcp', name: 'Cloud SQL'})
MATCH (tgt:Service {provider: 'alibaba', name: 'ApsaraDB RDS'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['Cloud SQL Insights', 'IAM database auth'],
  notes: 'MySQL/PostgreSQL compatible. Use DTS for online migration with minimal downtime.'
}]->(tgt);

// AWS RDS → Alibaba ApsaraDB RDS
MATCH (src:Service {provider: 'aws', name: 'RDS'})
MATCH (tgt:Service {provider: 'alibaba', name: 'ApsaraDB RDS'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['RDS Proxy', 'Performance Insights granularity'],
  notes: 'MySQL/PostgreSQL fully compatible. Use DTS for cross-cloud replication and cutover.'
}]->(tgt);

// GCP Cloud Spanner → Alibaba PolarDB
MATCH (src:Service {provider: 'gcp', name: 'Cloud Spanner'})
MATCH (tgt:Service {provider: 'alibaba', name: 'PolarDB'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.75,
  unsupported_features: ['TrueTime external consistency', 'multi-region writes'],
  notes: 'PolarDB offers distributed SQL but different consistency model. Schema adaptation needed.'
}]->(tgt);

// AWS Aurora → Alibaba PolarDB
MATCH (src:Service {provider: 'aws', name: 'Aurora'})
MATCH (tgt:Service {provider: 'alibaba', name: 'PolarDB'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['Aurora Serverless v2', 'Global Database'],
  notes: 'Both MySQL/PostgreSQL-compatible distributed databases. DTS supports online migration.'
}]->(tgt);

// GCP Firestore → Alibaba Table Store
MATCH (src:Service {provider: 'gcp', name: 'Firestore'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Table Store'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.70,
  unsupported_features: ['real-time listeners', 'offline persistence', 'Firebase SDK'],
  notes: 'Document model supported but API differs significantly. Application code changes required.'
}]->(tgt);

// AWS DynamoDB → Alibaba Table Store
MATCH (src:Service {provider: 'aws', name: 'DynamoDB'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Table Store'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.75,
  unsupported_features: ['DynamoDB Streams', 'Global Tables', 'DAX caching'],
  notes: 'Key-value and document operations map well. Streams need alternative (e.g., Tunnel Service).'
}]->(tgt);

// AWS DocumentDB → Alibaba Table Store
MATCH (src:Service {provider: 'aws', name: 'DocumentDB'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Table Store'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.65,
  unsupported_features: ['MongoDB wire protocol', 'change streams'],
  notes: 'Different data model. Consider ApsaraDB for MongoDB as alternative if MongoDB compatibility needed.'
}]->(tgt);

// GCP Bigtable → Alibaba Lindorm
MATCH (src:Service {provider: 'gcp', name: 'Bigtable'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Lindorm'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['HBase replication', 'Bigtable emulator'],
  notes: 'Lindorm supports HBase-compatible API. Wide-column model maps directly.'
}]->(tgt);

// ─── Networking Equivalencies ───────────────────────────────

// GCP VPC → Alibaba VPC
MATCH (src:Service {provider: 'gcp', name: 'VPC'})
MATCH (tgt:Service {provider: 'alibaba', name: 'VPC'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['Shared VPC', 'VPC Service Controls'],
  notes: 'Network topology recreation needed. CIDR blocks and subnets map directly.'
}]->(tgt);

// AWS VPC → Alibaba VPC
MATCH (src:Service {provider: 'aws', name: 'VPC'})
MATCH (tgt:Service {provider: 'alibaba', name: 'VPC'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['Transit Gateway', 'VPC Endpoints (all types)'],
  notes: 'VSwitch maps to subnet. Security groups compatible. Route tables need recreation.'
}]->(tgt);

// GCP Cloud Load Balancing → Alibaba SLB
MATCH (src:Service {provider: 'gcp', name: 'Cloud Load Balancing'})
MATCH (tgt:Service {provider: 'alibaba', name: 'SLB'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['global anycast', 'URL maps complexity'],
  notes: 'L4/L7 load balancing available. Global LB requires DCDN or multi-region SLB setup.'
}]->(tgt);

// AWS ELB → Alibaba SLB
MATCH (src:Service {provider: 'aws', name: 'ELB'})
MATCH (tgt:Service {provider: 'alibaba', name: 'SLB'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['WAF integration (built-in)', 'connection draining details'],
  notes: 'ALB/NLB map to SLB Layer 7/Layer 4. Health checks and routing rules compatible.'
}]->(tgt);

// GCP Cloud CDN → Alibaba CDN
MATCH (src:Service {provider: 'gcp', name: 'Cloud CDN'})
MATCH (tgt:Service {provider: 'alibaba', name: 'CDN'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['signed URL cookie policy'],
  notes: 'CDN configuration maps directly. Alibaba CDN has extensive Asia-Pacific PoP coverage.'
}]->(tgt);

// AWS CloudFront → Alibaba CDN
MATCH (src:Service {provider: 'aws', name: 'CloudFront'})
MATCH (tgt:Service {provider: 'alibaba', name: 'CDN'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.90,
  unsupported_features: ['Lambda@Edge', 'CloudFront Functions'],
  notes: 'Distribution config maps to CDN domain. Edge functions need alternative approach.'
}]->(tgt);

// ─── Messaging Equivalencies ────────────────────────────────

// GCP Pub/Sub → Alibaba Message Queue
MATCH (src:Service {provider: 'gcp', name: 'Pub/Sub'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Message Queue'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.80,
  unsupported_features: ['exactly-once delivery', 'schema registry'],
  notes: 'Topic/subscription model maps to MQ topics. Message ordering semantics differ.'
}]->(tgt);

// AWS SQS → Alibaba Message Queue
MATCH (src:Service {provider: 'aws', name: 'SQS'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Message Queue'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.80,
  unsupported_features: ['FIFO deduplication', 'dead letter queue (auto)'],
  notes: 'Queue semantics similar. Visibility timeout and retry policies need reconfiguration.'
}]->(tgt);

// AWS SNS → Alibaba Message Queue
MATCH (src:Service {provider: 'aws', name: 'SNS'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Message Queue'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.75,
  unsupported_features: ['SMS/email delivery', 'mobile push', 'fan-out subscriptions'],
  notes: 'Pub/Sub pattern maps to MQ topics. Non-HTTP endpoints need separate notification service.'
}]->(tgt);

// ─── Container Registry Equivalencies ───────────────────────

// GCP Artifact Registry → Alibaba Container Registry (ACR)
MATCH (src:Service {provider: 'gcp', name: 'Artifact Registry'})
MATCH (tgt:Service {provider: 'alibaba', name: 'Container Registry (ACR)'})
CREATE (src)-[:EQUIVALENT_TO {
  compatibility_score: 0.85,
  unsupported_features: ['multi-format artifact support (npm, Maven)'],
  notes: 'Container images migrate directly via docker pull/push. Tag and digest preserved.'
}]->(tgt);
