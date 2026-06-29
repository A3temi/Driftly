# ─────────────────────────────────────────────────────────────────────────────
# Driftly — Alibaba Cloud Deployment
# Provisions ECS instance (backend + Neo4j) and OSS bucket (frontend static)
# ─────────────────────────────────────────────────────────────────────────────

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    alicloud = {
      source  = "aliyun/alicloud"
      version = "~> 1.220.0"
    }
  }
}

provider "alicloud" {
  access_key = var.alicloud_access_key
  secret_key = var.alicloud_secret_key
  region     = var.region
}

# ─── VPC & Network ─────────────────────────────────────────────────────────

resource "alicloud_vpc" "driftly_vpc" {
  vpc_name   = "driftly-vpc"
  cidr_block = "172.16.0.0/16"
}

resource "alicloud_vswitch" "driftly_vswitch" {
  vpc_id       = alicloud_vpc.driftly_vpc.id
  cidr_block   = "172.16.0.0/24"
  zone_id      = "${var.region}-a"
  vswitch_name = "driftly-vswitch"
}

resource "alicloud_security_group" "driftly_sg" {
  name   = "driftly-sg"
  vpc_id = alicloud_vpc.driftly_vpc.id
}

resource "alicloud_security_group_rule" "allow_http" {
  type              = "ingress"
  ip_protocol       = "tcp"
  nic_type          = "intranet"
  policy            = "accept"
  port_range        = "8000/8000"
  priority          = 1
  security_group_id = alicloud_security_group.driftly_sg.id
  cidr_ip           = "0.0.0.0/0"
}

resource "alicloud_security_group_rule" "allow_neo4j_bolt" {
  type              = "ingress"
  ip_protocol       = "tcp"
  nic_type          = "intranet"
  policy            = "accept"
  port_range        = "7687/7687"
  priority          = 1
  security_group_id = alicloud_security_group.driftly_sg.id
  cidr_ip           = "0.0.0.0/0"
}

resource "alicloud_security_group_rule" "allow_ssh" {
  type              = "ingress"
  ip_protocol       = "tcp"
  nic_type          = "intranet"
  policy            = "accept"
  port_range        = "22/22"
  priority          = 1
  security_group_id = alicloud_security_group.driftly_sg.id
  cidr_ip           = "0.0.0.0/0"
}

# ─── ECS Instance (Backend + Neo4j) ────────────────────────────────────────

resource "alicloud_instance" "driftly_backend" {
  instance_name        = "driftly-backend"
  instance_type        = var.instance_type
  image_id             = "ubuntu_22_04_x64_20G_alibase_20240101.vhd"
  security_groups      = [alicloud_security_group.driftly_sg.id]
  vswitch_id           = alicloud_vswitch.driftly_vswitch.id
  internet_max_bandwidth_out = 10
  system_disk_category = "cloud_essd"
  system_disk_size     = 80

  user_data = base64encode(<<-EOF
    #!/bin/bash
    set -e

    # Install Docker
    curl -fsSL https://get.docker.com | sh
    systemctl enable docker && systemctl start docker

    # Install Docker Compose
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
      -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose

    # Clone and deploy Driftly
    cd /opt
    git clone https://github.com/your-org/driftly.git
    cd driftly/docker

    # Create .env from instance metadata/secrets
    cat > .env <<ENVFILE
    QWEN_API_KEY=${var.qwen_api_key}
    NEO4J_PASSWORD=${var.neo4j_password}
    QWEN_MODEL=qwen-plus
    LOG_LEVEL=info
    ENVFILE

    docker-compose up -d
  EOF
  )

  tags = {
    Project = "Driftly"
    Environment = "production"
    Hackathon   = "track-4-autopilot-agent"
  }
}

# ─── OSS Bucket (Frontend Static Hosting) ──────────────────────────────────

resource "alicloud_oss_bucket" "driftly_frontend" {
  bucket = var.oss_bucket_name
  acl    = "public-read"

  website {
    index_document = "index.html"
    error_document = "404.html"
  }

  tags = {
    Project = "Driftly"
    Purpose = "frontend-static-hosting"
  }
}
