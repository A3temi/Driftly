// ============================================================
// Cost Knowledge Graph (CKG) — Pricing Tiers
// ============================================================
// Creates PricingTier nodes and HAS_TIER relationships.
// Prices are approximate USD values based on public pricing pages.

// ─── GCP Compute Engine Pricing ─────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Compute Engine'})
CREATE (t1:PricingTier {
  id: 'gcp-ce-n1-standard-1',
  tier_name: 'n1-standard-1',
  billing_unit: 'hour',
  unit_price: 0.0475,
  vcpus: 1,
  memory_gb: 3.75,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-ce-n1-standard-4',
  tier_name: 'n1-standard-4',
  billing_unit: 'hour',
  unit_price: 0.1900,
  vcpus: 4,
  memory_gb: 15,
  region: 'us-central1'
})
CREATE (t3:PricingTier {
  id: 'gcp-ce-n1-standard-8',
  tier_name: 'n1-standard-8',
  billing_unit: 'hour',
  unit_price: 0.3800,
  vcpus: 8,
  memory_gb: 30,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── GCP Cloud Run Pricing ──────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Cloud Run'})
CREATE (t1:PricingTier {
  id: 'gcp-cr-cpu',
  tier_name: 'vCPU-second',
  billing_unit: 'vcpu_second',
  unit_price: 0.000024,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-cr-memory',
  tier_name: 'GiB-second',
  billing_unit: 'gib_second',
  unit_price: 0.0000025,
  region: 'us-central1'
})
CREATE (t3:PricingTier {
  id: 'gcp-cr-requests',
  tier_name: 'Requests',
  billing_unit: 'million_requests',
  unit_price: 0.40,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── GCP GKE Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'GKE'})
CREATE (t1:PricingTier {
  id: 'gcp-gke-management',
  tier_name: 'Cluster management fee',
  billing_unit: 'hour',
  unit_price: 0.10,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-gke-autopilot-cpu',
  tier_name: 'Autopilot vCPU',
  billing_unit: 'vcpu_hour',
  unit_price: 0.0445,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── GCP Cloud Functions Pricing ────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Cloud Functions'})
CREATE (t1:PricingTier {
  id: 'gcp-cf-invocations',
  tier_name: 'Invocations',
  billing_unit: 'million_invocations',
  unit_price: 0.40,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-cf-compute',
  tier_name: 'Compute time (256MB)',
  billing_unit: 'ghz_second',
  unit_price: 0.0000100,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── GCP Cloud Storage Pricing ──────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Cloud Storage'})
CREATE (t1:PricingTier {
  id: 'gcp-gcs-standard',
  tier_name: 'Standard storage',
  billing_unit: 'gb_month',
  unit_price: 0.020,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-gcs-nearline',
  tier_name: 'Nearline storage',
  billing_unit: 'gb_month',
  unit_price: 0.010,
  region: 'us-central1'
})
CREATE (t3:PricingTier {
  id: 'gcp-gcs-operations',
  tier_name: 'Class A operations',
  billing_unit: 'ten_thousand_operations',
  unit_price: 0.05,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── GCP Filestore Pricing ──────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Filestore'})
CREATE (t1:PricingTier {
  id: 'gcp-fs-basic-hdd',
  tier_name: 'Basic HDD',
  billing_unit: 'gb_month',
  unit_price: 0.044,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-fs-basic-ssd',
  tier_name: 'Basic SSD',
  billing_unit: 'gb_month',
  unit_price: 0.170,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── GCP Cloud SQL Pricing ──────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Cloud SQL'})
CREATE (t1:PricingTier {
  id: 'gcp-sql-db-n1-standard-1',
  tier_name: 'db-n1-standard-1',
  billing_unit: 'hour',
  unit_price: 0.0150,
  vcpus: 1,
  memory_gb: 3.75,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-sql-db-n1-standard-4',
  tier_name: 'db-n1-standard-4',
  billing_unit: 'hour',
  unit_price: 0.0600,
  vcpus: 4,
  memory_gb: 15,
  region: 'us-central1'
})
CREATE (t3:PricingTier {
  id: 'gcp-sql-storage-ssd',
  tier_name: 'SSD storage',
  billing_unit: 'gb_month',
  unit_price: 0.170,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── GCP Cloud Spanner Pricing ──────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Cloud Spanner'})
CREATE (t1:PricingTier {
  id: 'gcp-spanner-node',
  tier_name: 'Node',
  billing_unit: 'node_hour',
  unit_price: 0.90,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-spanner-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.30,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── GCP Firestore Pricing ──────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Firestore'})
CREATE (t1:PricingTier {
  id: 'gcp-firestore-reads',
  tier_name: 'Document reads',
  billing_unit: 'hundred_thousand_reads',
  unit_price: 0.06,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-firestore-writes',
  tier_name: 'Document writes',
  billing_unit: 'hundred_thousand_writes',
  unit_price: 0.18,
  region: 'us-central1'
})
CREATE (t3:PricingTier {
  id: 'gcp-firestore-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.18,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── GCP Bigtable Pricing ───────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Bigtable'})
CREATE (t1:PricingTier {
  id: 'gcp-bt-node',
  tier_name: 'Node',
  billing_unit: 'node_hour',
  unit_price: 0.65,
  region: 'us-central1'
})
CREATE (t2:PricingTier {
  id: 'gcp-bt-ssd-storage',
  tier_name: 'SSD storage',
  billing_unit: 'gb_month',
  unit_price: 0.17,
  region: 'us-central1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── GCP Networking Pricing ─────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Cloud Load Balancing'})
CREATE (t1:PricingTier {
  id: 'gcp-lb-forwarding-rule',
  tier_name: 'Forwarding rule',
  billing_unit: 'hour',
  unit_price: 0.025,
  region: 'global'
})
CREATE (t2:PricingTier {
  id: 'gcp-lb-data-processed',
  tier_name: 'Data processed',
  billing_unit: 'gb',
  unit_price: 0.008,
  region: 'global'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

MATCH (s:Service {provider: 'gcp', name: 'Cloud CDN'})
CREATE (t1:PricingTier {
  id: 'gcp-cdn-egress',
  tier_name: 'Cache egress (North America)',
  billing_unit: 'gb',
  unit_price: 0.08,
  region: 'global'
})
CREATE (t2:PricingTier {
  id: 'gcp-cdn-requests',
  tier_name: 'HTTP requests',
  billing_unit: 'ten_thousand_requests',
  unit_price: 0.01,
  region: 'global'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── GCP Pub/Sub Pricing ────────────────────────────────────

MATCH (s:Service {provider: 'gcp', name: 'Pub/Sub'})
CREATE (t1:PricingTier {
  id: 'gcp-pubsub-message-delivery',
  tier_name: 'Message delivery',
  billing_unit: 'tib',
  unit_price: 40.00,
  region: 'global'
})
CREATE (s)-[:HAS_TIER]->(t1);

// ─── AWS EC2 Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'EC2'})
CREATE (t1:PricingTier {
  id: 'aws-ec2-t3-medium',
  tier_name: 't3.medium',
  billing_unit: 'hour',
  unit_price: 0.0416,
  vcpus: 2,
  memory_gb: 4,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-ec2-m5-large',
  tier_name: 'm5.large',
  billing_unit: 'hour',
  unit_price: 0.0960,
  vcpus: 2,
  memory_gb: 8,
  region: 'us-east-1'
})
CREATE (t3:PricingTier {
  id: 'aws-ec2-m5-xlarge',
  tier_name: 'm5.xlarge',
  billing_unit: 'hour',
  unit_price: 0.1920,
  vcpus: 4,
  memory_gb: 16,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── AWS Lambda Pricing ─────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'Lambda'})
CREATE (t1:PricingTier {
  id: 'aws-lambda-requests',
  tier_name: 'Requests',
  billing_unit: 'million_requests',
  unit_price: 0.20,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-lambda-duration',
  tier_name: 'Duration (128MB)',
  billing_unit: 'gb_second',
  unit_price: 0.0000166667,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── AWS EKS Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'EKS'})
CREATE (t1:PricingTier {
  id: 'aws-eks-cluster',
  tier_name: 'Cluster',
  billing_unit: 'hour',
  unit_price: 0.10,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1);

// ─── AWS ECS Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'ECS'})
CREATE (t1:PricingTier {
  id: 'aws-ecs-fargate-vcpu',
  tier_name: 'Fargate vCPU',
  billing_unit: 'vcpu_hour',
  unit_price: 0.04048,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-ecs-fargate-memory',
  tier_name: 'Fargate memory',
  billing_unit: 'gb_hour',
  unit_price: 0.004445,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── AWS S3 Pricing ─────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'S3'})
CREATE (t1:PricingTier {
  id: 'aws-s3-standard',
  tier_name: 'Standard storage',
  billing_unit: 'gb_month',
  unit_price: 0.023,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-s3-ia',
  tier_name: 'Infrequent Access',
  billing_unit: 'gb_month',
  unit_price: 0.0125,
  region: 'us-east-1'
})
CREATE (t3:PricingTier {
  id: 'aws-s3-put-requests',
  tier_name: 'PUT requests',
  billing_unit: 'thousand_requests',
  unit_price: 0.005,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── AWS EFS Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'EFS'})
CREATE (t1:PricingTier {
  id: 'aws-efs-standard',
  tier_name: 'Standard storage',
  billing_unit: 'gb_month',
  unit_price: 0.30,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-efs-ia',
  tier_name: 'Infrequent Access',
  billing_unit: 'gb_month',
  unit_price: 0.025,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── AWS RDS Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'RDS'})
CREATE (t1:PricingTier {
  id: 'aws-rds-db-t3-medium',
  tier_name: 'db.t3.medium',
  billing_unit: 'hour',
  unit_price: 0.0680,
  vcpus: 2,
  memory_gb: 4,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-rds-db-m5-large',
  tier_name: 'db.m5.large',
  billing_unit: 'hour',
  unit_price: 0.1710,
  vcpus: 2,
  memory_gb: 8,
  region: 'us-east-1'
})
CREATE (t3:PricingTier {
  id: 'aws-rds-storage-gp2',
  tier_name: 'GP2 storage',
  billing_unit: 'gb_month',
  unit_price: 0.115,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── AWS DynamoDB Pricing ───────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'DynamoDB'})
CREATE (t1:PricingTier {
  id: 'aws-ddb-wcu',
  tier_name: 'Write capacity unit',
  billing_unit: 'wcu_hour',
  unit_price: 0.00065,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-ddb-rcu',
  tier_name: 'Read capacity unit',
  billing_unit: 'rcu_hour',
  unit_price: 0.00013,
  region: 'us-east-1'
})
CREATE (t3:PricingTier {
  id: 'aws-ddb-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.25,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── AWS Aurora Pricing ─────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'Aurora'})
CREATE (t1:PricingTier {
  id: 'aws-aurora-db-r5-large',
  tier_name: 'db.r5.large',
  billing_unit: 'hour',
  unit_price: 0.2900,
  vcpus: 2,
  memory_gb: 16,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-aurora-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.10,
  region: 'us-east-1'
})
CREATE (t3:PricingTier {
  id: 'aws-aurora-io',
  tier_name: 'I/O requests',
  billing_unit: 'million_requests',
  unit_price: 0.20,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── AWS DocumentDB Pricing ─────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'DocumentDB'})
CREATE (t1:PricingTier {
  id: 'aws-docdb-db-r5-large',
  tier_name: 'db.r5.large',
  billing_unit: 'hour',
  unit_price: 0.2770,
  vcpus: 2,
  memory_gb: 16,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-docdb-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.10,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── AWS Networking Pricing ─────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'ELB'})
CREATE (t1:PricingTier {
  id: 'aws-alb-hour',
  tier_name: 'ALB hour',
  billing_unit: 'hour',
  unit_price: 0.0225,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-alb-lcu',
  tier_name: 'LCU hour',
  billing_unit: 'lcu_hour',
  unit_price: 0.008,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

MATCH (s:Service {provider: 'aws', name: 'CloudFront'})
CREATE (t1:PricingTier {
  id: 'aws-cf-data-transfer',
  tier_name: 'Data transfer (first 10TB)',
  billing_unit: 'gb',
  unit_price: 0.085,
  region: 'global'
})
CREATE (t2:PricingTier {
  id: 'aws-cf-requests',
  tier_name: 'HTTPS requests',
  billing_unit: 'ten_thousand_requests',
  unit_price: 0.01,
  region: 'global'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── AWS SQS Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'SQS'})
CREATE (t1:PricingTier {
  id: 'aws-sqs-requests',
  tier_name: 'Standard queue requests',
  billing_unit: 'million_requests',
  unit_price: 0.40,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1);

// ─── AWS SNS Pricing ────────────────────────────────────────

MATCH (s:Service {provider: 'aws', name: 'SNS'})
CREATE (t1:PricingTier {
  id: 'aws-sns-publishes',
  tier_name: 'Publishes',
  billing_unit: 'million_publishes',
  unit_price: 0.50,
  region: 'us-east-1'
})
CREATE (t2:PricingTier {
  id: 'aws-sns-deliveries',
  tier_name: 'HTTP deliveries',
  billing_unit: 'million_deliveries',
  unit_price: 0.60,
  region: 'us-east-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba Cloud ECS Pricing (~20% lower than GCP/AWS) ────

MATCH (s:Service {provider: 'alibaba', name: 'ECS'})
CREATE (t1:PricingTier {
  id: 'ali-ecs-g6-large',
  tier_name: 'ecs.g6.large',
  billing_unit: 'hour',
  unit_price: 0.038,
  vcpus: 2,
  memory_gb: 8,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-ecs-g6-xlarge',
  tier_name: 'ecs.g6.xlarge',
  billing_unit: 'hour',
  unit_price: 0.076,
  vcpus: 4,
  memory_gb: 16,
  region: 'ap-southeast-1'
})
CREATE (t3:PricingTier {
  id: 'ali-ecs-g6-2xlarge',
  tier_name: 'ecs.g6.2xlarge',
  billing_unit: 'hour',
  unit_price: 0.152,
  vcpus: 8,
  memory_gb: 32,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── Alibaba ACK (Container Service) Pricing ────────────────

MATCH (s:Service {provider: 'alibaba', name: 'Container Service (ACK)'})
CREATE (t1:PricingTier {
  id: 'ali-ack-cluster',
  tier_name: 'Professional managed cluster',
  billing_unit: 'hour',
  unit_price: 0.074,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-ack-worker-node',
  tier_name: 'Worker node (ecs.g6.large)',
  billing_unit: 'hour',
  unit_price: 0.038,
  vcpus: 2,
  memory_gb: 8,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba Function Compute Pricing ───────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'Function Compute'})
CREATE (t1:PricingTier {
  id: 'ali-fc-invocations',
  tier_name: 'Invocations',
  billing_unit: 'million_invocations',
  unit_price: 0.20,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-fc-execution',
  tier_name: 'Execution duration (128MB)',
  billing_unit: 'gb_second',
  unit_price: 0.0000110,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba Elastic Container Instance Pricing ─────────────

MATCH (s:Service {provider: 'alibaba', name: 'Elastic Container Instance'})
CREATE (t1:PricingTier {
  id: 'ali-eci-vcpu',
  tier_name: 'vCPU',
  billing_unit: 'vcpu_hour',
  unit_price: 0.0325,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-eci-memory',
  tier_name: 'Memory',
  billing_unit: 'gb_hour',
  unit_price: 0.0035,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba OSS Pricing ────────────────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'Object Storage Service (OSS)'})
CREATE (t1:PricingTier {
  id: 'ali-oss-standard',
  tier_name: 'Standard storage',
  billing_unit: 'gb_month',
  unit_price: 0.015,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-oss-ia',
  tier_name: 'Infrequent Access',
  billing_unit: 'gb_month',
  unit_price: 0.008,
  region: 'ap-southeast-1'
})
CREATE (t3:PricingTier {
  id: 'ali-oss-requests',
  tier_name: 'PUT requests',
  billing_unit: 'ten_thousand_requests',
  unit_price: 0.01,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── Alibaba NAS Pricing ────────────────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'NAS'})
CREATE (t1:PricingTier {
  id: 'ali-nas-capacity',
  tier_name: 'Capacity storage',
  billing_unit: 'gb_month',
  unit_price: 0.035,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-nas-performance',
  tier_name: 'Performance storage',
  billing_unit: 'gb_month',
  unit_price: 0.130,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba ApsaraDB RDS Pricing ──────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'ApsaraDB RDS'})
CREATE (t1:PricingTier {
  id: 'ali-rds-2c4g',
  tier_name: 'rds.mysql.s3.large (2C4G)',
  billing_unit: 'hour',
  unit_price: 0.054,
  vcpus: 2,
  memory_gb: 4,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-rds-4c8g',
  tier_name: 'rds.mysql.s3.xlarge (4C8G)',
  billing_unit: 'hour',
  unit_price: 0.108,
  vcpus: 4,
  memory_gb: 8,
  region: 'ap-southeast-1'
})
CREATE (t3:PricingTier {
  id: 'ali-rds-storage-essd',
  tier_name: 'ESSD cloud disk',
  billing_unit: 'gb_month',
  unit_price: 0.096,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── Alibaba PolarDB Pricing ────────────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'PolarDB'})
CREATE (t1:PricingTier {
  id: 'ali-polardb-2c8g',
  tier_name: 'polar.mysql.g2.medium (2C8G)',
  billing_unit: 'hour',
  unit_price: 0.220,
  vcpus: 2,
  memory_gb: 8,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-polardb-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.070,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba Lindorm Pricing ────────────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'Lindorm'})
CREATE (t1:PricingTier {
  id: 'ali-lindorm-4c16g',
  tier_name: 'lindorm.g.xlarge (4C16G)',
  billing_unit: 'hour',
  unit_price: 0.50,
  vcpus: 4,
  memory_gb: 16,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-lindorm-storage',
  tier_name: 'Standard storage',
  billing_unit: 'gb_month',
  unit_price: 0.12,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba Table Store Pricing ────────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'Table Store'})
CREATE (t1:PricingTier {
  id: 'ali-tablestore-cu-read',
  tier_name: 'Read capacity unit',
  billing_unit: 'cu_hour',
  unit_price: 0.00009,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-tablestore-cu-write',
  tier_name: 'Write capacity unit',
  billing_unit: 'cu_hour',
  unit_price: 0.00045,
  region: 'ap-southeast-1'
})
CREATE (t3:PricingTier {
  id: 'ali-tablestore-storage',
  tier_name: 'Storage',
  billing_unit: 'gb_month',
  unit_price: 0.18,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2)
CREATE (s)-[:HAS_TIER]->(t3);

// ─── Alibaba Networking Pricing ─────────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'SLB'})
CREATE (t1:PricingTier {
  id: 'ali-slb-instance',
  tier_name: 'Instance',
  billing_unit: 'hour',
  unit_price: 0.018,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-slb-traffic',
  tier_name: 'Traffic',
  billing_unit: 'gb',
  unit_price: 0.006,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

MATCH (s:Service {provider: 'alibaba', name: 'CDN'})
CREATE (t1:PricingTier {
  id: 'ali-cdn-traffic',
  tier_name: 'Traffic (Asia Pacific)',
  billing_unit: 'gb',
  unit_price: 0.065,
  region: 'global'
})
CREATE (t2:PricingTier {
  id: 'ali-cdn-requests',
  tier_name: 'HTTPS requests',
  billing_unit: 'ten_thousand_requests',
  unit_price: 0.008,
  region: 'global'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);

// ─── Alibaba Message Queue Pricing ──────────────────────────

MATCH (s:Service {provider: 'alibaba', name: 'Message Queue'})
CREATE (t1:PricingTier {
  id: 'ali-mq-api-calls',
  tier_name: 'API calls',
  billing_unit: 'million_calls',
  unit_price: 0.30,
  region: 'ap-southeast-1'
})
CREATE (t2:PricingTier {
  id: 'ali-mq-topic-messages',
  tier_name: 'Topic messages',
  billing_unit: 'million_messages',
  unit_price: 2.00,
  region: 'ap-southeast-1'
})
CREATE (s)-[:HAS_TIER]->(t1)
CREATE (s)-[:HAS_TIER]->(t2);
