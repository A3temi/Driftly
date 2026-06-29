#!/bin/bash
# Neo4j 5.x initialization script
# Creates the cost_kg and infra_kg databases on first startup.
#
# This script runs after Neo4j starts via the /docker-entrypoint-initdb.d/ hook.
# Neo4j 5.x supports multiple databases out of the box (no Enterprise needed for
# basic multi-db in community edition 5.x with SHOW DATABASES/CREATE DATABASE).

set -e

echo "=== Driftly: Initializing Neo4j databases ==="

# Wait for Neo4j to be fully ready
until cypher-shell -u neo4j -p "${NEO4J_PASSWORD:-driftly_dev}" "RETURN 1" > /dev/null 2>&1; do
  echo "Waiting for Neo4j to be ready..."
  sleep 2
done

echo "Neo4j is ready. Creating databases..."

# Create cost_kg database (stores pricing and equivalency data)
cypher-shell -u neo4j -p "${NEO4J_PASSWORD:-driftly_dev}" \
  "CREATE DATABASE cost_kg IF NOT EXISTS;" 2>/dev/null || \
  echo "Note: cost_kg database already exists or multi-db requires Neo4j Enterprise. Using default database with labels."

# Create infra_kg database (stores per-user infrastructure graphs)
cypher-shell -u neo4j -p "${NEO4J_PASSWORD:-driftly_dev}" \
  "CREATE DATABASE infra_kg IF NOT EXISTS;" 2>/dev/null || \
  echo "Note: infra_kg database already exists or multi-db requires Neo4j Enterprise. Using default database with labels."

echo "=== Driftly: Neo4j initialization complete ==="
