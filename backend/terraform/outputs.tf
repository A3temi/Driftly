# ─────────────────────────────────────────────────────────────────────────────
# Driftly — Terraform Outputs
# ─────────────────────────────────────────────────────────────────────────────

output "backend_public_ip" {
  description = "Public IP address of the Driftly backend ECS instance"
  value       = alicloud_instance.driftly_backend.public_ip
}

output "backend_instance_id" {
  description = "ECS instance ID"
  value       = alicloud_instance.driftly_backend.id
}

output "oss_bucket_endpoint" {
  description = "OSS bucket endpoint for frontend static hosting"
  value       = "https://${alicloud_oss_bucket.driftly_frontend.bucket}.oss-${var.region}.aliyuncs.com"
}

output "oss_website_endpoint" {
  description = "OSS static website endpoint"
  value       = "https://${alicloud_oss_bucket.driftly_frontend.bucket}.oss-${var.region}.aliyuncs.com/index.html"
}

output "api_url" {
  description = "Backend API URL"
  value       = "http://${alicloud_instance.driftly_backend.public_ip}:8000"
}

output "neo4j_bolt_url" {
  description = "Neo4j Bolt connection URL"
  value       = "bolt://${alicloud_instance.driftly_backend.public_ip}:7687"
}
