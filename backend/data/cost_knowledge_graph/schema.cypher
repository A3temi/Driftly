// ============================================================
// Cost Knowledge Graph (CKG) — Neo4j Schema Definition
// ============================================================
// Defines constraints and indexes for the Driftly pricing graph.
// Run this FIRST before loading seed data.

// ─── Constraints ────────────────────────────────────────────

// Each service is uniquely identified by its provider + name combination
CREATE CONSTRAINT service_unique IF NOT EXISTS
FOR (s:Service) REQUIRE (s.provider, s.name) IS UNIQUE;

// Each pricing tier has a globally unique ID
CREATE CONSTRAINT pricing_tier_unique IF NOT EXISTS
FOR (t:PricingTier) REQUIRE t.id IS UNIQUE;

// ─── Indexes ────────────────────────────────────────────────

// Fast lookup by provider (used in get_all_services queries)
CREATE INDEX service_provider IF NOT EXISTS FOR (s:Service) ON (s.provider);

// Fast lookup by category (used in equivalency fallback queries)
CREATE INDEX service_category IF NOT EXISTS FOR (s:Service) ON (s.category);

// Fast lookup by service type (compute, storage, etc.)
CREATE INDEX service_type IF NOT EXISTS FOR (s:Service) ON (s.type);

// Index on pricing tier billing unit for cost queries
CREATE INDEX pricing_tier_billing_unit IF NOT EXISTS FOR (t:PricingTier) ON (t.billing_unit);
