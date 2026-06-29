// ============================================================
// Cost Knowledge Graph (CKG) — Service Nodes
// ============================================================
// Creates Service nodes for GCP, AWS, and Alibaba Cloud.
// Each service has: provider, name, category, type, description, regions.

// ─── GCP Services ───────────────────────────────────────────

// Compute
CREATE (s:Service {
  provider: 'gcp',
  name: 'Compute Engine',
  category: 'compute',
  type: 'virtual_machine',
  description: 'Scalable virtual machines on Google infrastructure',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud Run',
  category: 'serverless',
  type: 'serverless_container',
  description: 'Fully managed serverless container platform',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'GKE',
  category: 'container',
  type: 'kubernetes',
  description: 'Google Kubernetes Engine managed clusters',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud Functions',
  category: 'serverless',
  type: 'function_as_service',
  description: 'Event-driven serverless functions',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

// Storage
CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud Storage',
  category: 'storage',
  type: 'object_storage',
  description: 'Unified object storage with multiple storage classes',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Filestore',
  category: 'storage',
  type: 'file_storage',
  description: 'Managed NFS file storage',
  regions: ['us-central1', 'us-east1', 'europe-west1']
});

// Database
CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud SQL',
  category: 'database',
  type: 'relational_database',
  description: 'Managed MySQL, PostgreSQL, and SQL Server',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud Spanner',
  category: 'database',
  type: 'distributed_database',
  description: 'Globally distributed, horizontally scalable relational database',
  regions: ['us-central1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Firestore',
  category: 'database',
  type: 'document_database',
  description: 'NoSQL document database for web and mobile',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Bigtable',
  category: 'database',
  type: 'wide_column_store',
  description: 'Petabyte-scale NoSQL wide-column database',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

// Networking
CREATE (s:Service {
  provider: 'gcp',
  name: 'VPC',
  category: 'networking',
  type: 'virtual_network',
  description: 'Virtual Private Cloud networking',
  regions: ['global']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud Load Balancing',
  category: 'networking',
  type: 'load_balancer',
  description: 'Global and regional load balancing',
  regions: ['global']
});

CREATE (s:Service {
  provider: 'gcp',
  name: 'Cloud CDN',
  category: 'networking',
  type: 'cdn',
  description: 'Content delivery network',
  regions: ['global']
});

// Messaging
CREATE (s:Service {
  provider: 'gcp',
  name: 'Pub/Sub',
  category: 'serverless',
  type: 'message_queue',
  description: 'Real-time messaging and event streaming',
  regions: ['global']
});

// Container Registry
CREATE (s:Service {
  provider: 'gcp',
  name: 'Artifact Registry',
  category: 'container',
  type: 'container_registry',
  description: 'Container and artifact management',
  regions: ['us-central1', 'us-east1', 'europe-west1', 'asia-east1']
});

// ─── AWS Services ───────────────────────────────────────────

// Compute
CREATE (s:Service {
  provider: 'aws',
  name: 'EC2',
  category: 'compute',
  type: 'virtual_machine',
  description: 'Elastic Compute Cloud virtual servers',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'ECS',
  category: 'container',
  type: 'container_orchestration',
  description: 'Elastic Container Service',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'EKS',
  category: 'container',
  type: 'kubernetes',
  description: 'Elastic Kubernetes Service managed clusters',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'Lambda',
  category: 'serverless',
  type: 'function_as_service',
  description: 'Serverless compute for event-driven applications',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

// Storage
CREATE (s:Service {
  provider: 'aws',
  name: 'S3',
  category: 'storage',
  type: 'object_storage',
  description: 'Simple Storage Service object store',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'EFS',
  category: 'storage',
  type: 'file_storage',
  description: 'Elastic File System managed NFS',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

// Database
CREATE (s:Service {
  provider: 'aws',
  name: 'RDS',
  category: 'database',
  type: 'relational_database',
  description: 'Relational Database Service (MySQL, PostgreSQL, etc.)',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'DynamoDB',
  category: 'database',
  type: 'document_database',
  description: 'Managed NoSQL key-value and document database',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'Aurora',
  category: 'database',
  type: 'distributed_database',
  description: 'MySQL/PostgreSQL-compatible distributed relational database',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'DocumentDB',
  category: 'database',
  type: 'document_database',
  description: 'MongoDB-compatible document database',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1']
});

// Networking
CREATE (s:Service {
  provider: 'aws',
  name: 'VPC',
  category: 'networking',
  type: 'virtual_network',
  description: 'Virtual Private Cloud networking',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'ELB',
  category: 'networking',
  type: 'load_balancer',
  description: 'Elastic Load Balancing (ALB, NLB, CLB)',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'CloudFront',
  category: 'networking',
  type: 'cdn',
  description: 'Content delivery network',
  regions: ['global']
});

// Messaging
CREATE (s:Service {
  provider: 'aws',
  name: 'SQS',
  category: 'serverless',
  type: 'message_queue',
  description: 'Simple Queue Service',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'aws',
  name: 'SNS',
  category: 'serverless',
  type: 'pub_sub',
  description: 'Simple Notification Service',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
});

// ─── Alibaba Cloud Services ────────────────────────────────

// Compute
CREATE (s:Service {
  provider: 'alibaba',
  name: 'ECS',
  category: 'compute',
  type: 'virtual_machine',
  description: 'Elastic Compute Service virtual machines',
  regions: ['cn-hangzhou', 'cn-shanghai', 'cn-beijing', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'Container Service (ACK)',
  category: 'container',
  type: 'kubernetes',
  description: 'Container Service for Kubernetes (ACK)',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'Function Compute',
  category: 'serverless',
  type: 'function_as_service',
  description: 'Event-driven serverless compute platform',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'Elastic Container Instance',
  category: 'container',
  type: 'serverless_container',
  description: 'Serverless container instances without cluster management',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});

// Storage
CREATE (s:Service {
  provider: 'alibaba',
  name: 'Object Storage Service (OSS)',
  category: 'storage',
  type: 'object_storage',
  description: 'Massive, secure, low-cost cloud object storage',
  regions: ['cn-hangzhou', 'cn-shanghai', 'cn-beijing', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'NAS',
  category: 'storage',
  type: 'file_storage',
  description: 'Network Attached Storage file system',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});

// Database
CREATE (s:Service {
  provider: 'alibaba',
  name: 'ApsaraDB RDS',
  category: 'database',
  type: 'relational_database',
  description: 'Managed relational database (MySQL, PostgreSQL, SQL Server)',
  regions: ['cn-hangzhou', 'cn-shanghai', 'cn-beijing', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'PolarDB',
  category: 'database',
  type: 'distributed_database',
  description: 'Cloud-native distributed relational database',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'Lindorm',
  category: 'database',
  type: 'wide_column_store',
  description: 'Multi-model database for time-series, wide-column, and search',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'Table Store',
  category: 'database',
  type: 'document_database',
  description: 'NoSQL wide-column and document database',
  regions: ['cn-hangzhou', 'cn-shanghai', 'cn-beijing', 'ap-southeast-1', 'us-west-1']
});

// Networking
CREATE (s:Service {
  provider: 'alibaba',
  name: 'VPC',
  category: 'networking',
  type: 'virtual_network',
  description: 'Virtual Private Cloud networking',
  regions: ['cn-hangzhou', 'cn-shanghai', 'cn-beijing', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'SLB',
  category: 'networking',
  type: 'load_balancer',
  description: 'Server Load Balancer',
  regions: ['cn-hangzhou', 'cn-shanghai', 'cn-beijing', 'ap-southeast-1', 'us-west-1']
});

CREATE (s:Service {
  provider: 'alibaba',
  name: 'CDN',
  category: 'networking',
  type: 'cdn',
  description: 'Alibaba Cloud Content Delivery Network',
  regions: ['global']
});

// Messaging
CREATE (s:Service {
  provider: 'alibaba',
  name: 'Message Queue',
  category: 'serverless',
  type: 'message_queue',
  description: 'Distributed message queue service',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});

// Container Registry
CREATE (s:Service {
  provider: 'alibaba',
  name: 'Container Registry (ACR)',
  category: 'container',
  type: 'container_registry',
  description: 'Container image hosting and management',
  regions: ['cn-hangzhou', 'cn-shanghai', 'ap-southeast-1', 'us-west-1']
});
