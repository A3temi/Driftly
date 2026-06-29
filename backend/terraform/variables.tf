# ─────────────────────────────────────────────────────────────────────────────
# Driftly — Terraform Variables
# ─────────────────────────────────────────────────────────────────────────────

variable "region" {
  description = "Alibaba Cloud region for deployment"
  type        = string
  default     = "ap-southeast-1"
}

variable "alicloud_access_key" {
  description = "Alibaba Cloud Access Key ID"
  type        = string
  sensitive   = true
}

variable "alicloud_secret_key" {
  description = "Alibaba Cloud Access Key Secret"
  type        = string
  sensitive   = true
}

variable "instance_type" {
  description = "ECS instance type for backend + Neo4j"
  type        = string
  default     = "ecs.g7.xlarge"
}

variable "qwen_api_key" {
  description = "DashScope API key for Qwen Cloud"
  type        = string
  sensitive   = true
}

variable "neo4j_password" {
  description = "Password for Neo4j database"
  type        = string
  sensitive   = true
  default     = "driftly_prod_secure"
}

variable "oss_bucket_name" {
  description = "OSS bucket name for frontend static hosting"
  type        = string
  default     = "driftly-frontend-static"
}
