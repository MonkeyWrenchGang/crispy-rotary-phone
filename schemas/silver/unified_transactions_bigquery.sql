-- Production-ready unified transactions table (BigQuery)
-- Notes:
-- 1) Replace `your_project.your_dataset` with deployment values.
-- 2) Use MERGE-based upserts keyed by (tenant_id, source_system, source_transaction_id, _cdc_sequence_id).
-- 3) Keep rail-specific attributes in rail_details_json validated upstream against versioned JSON Schemas.

CREATE TABLE IF NOT EXISTS `your_project.your_dataset.unified_transactions`
(
  -- Identity and tenancy
  transaction_id STRING NOT NULL OPTIONS(description = "Globally unique transaction identifier"),
  tenant_id STRING NOT NULL OPTIONS(description = "Tenant/FI identifier used for row-level isolation"),
  source_system STRING NOT NULL OPTIONS(description = "Source platform identifier (ipay, eps, payrailz, cps, etc.)"),
  source_transaction_id STRING NOT NULL OPTIONS(description = "Transaction id from source system"),
  event_id STRING NOT NULL OPTIONS(description = "Unique CDC/event identifier from ingestion pipeline"),

  -- Canonical classification
  payment_type STRING NOT NULL OPTIONS(description = "Canonical payment type: ACH, WIRE, CARD, ZELLE, RTP, FEDNOW, CHECK, RDC, BILLPAY"),
  payment_rail STRING NOT NULL OPTIONS(description = "Underlying network/rail"),
  direction STRING NOT NULL OPTIONS(description = "INBOUND or OUTBOUND"),
  channel STRING OPTIONS(description = "Originating channel (ONLINE, MOBILE, BRANCH, API, FILE, etc.)"),

  -- Amount/time/status
  amount NUMERIC NOT NULL OPTIONS(description = "Transaction amount in transaction currency"),
  currency_code STRING NOT NULL OPTIONS(description = "ISO-4217 currency code"),
  fee_amount NUMERIC OPTIONS(description = "Associated fee amount"),
  transaction_ts TIMESTAMP NOT NULL OPTIONS(description = "Business transaction timestamp"),
  effective_date DATE OPTIONS(description = "Effective/value date"),
  settlement_date DATE OPTIONS(description = "Settlement date"),
  status STRING NOT NULL OPTIONS(description = "Canonical lifecycle status"),
  status_reason_code STRING OPTIONS(description = "Standardized reason/return/reject code"),

  -- Common party fields (sensitive values should be tokenized upstream)
  originator_party_id STRING OPTIONS(description = "Tokenized sender/originator id"),
  originator_account_token STRING OPTIONS(description = "Tokenized sender account"),
  originator_routing_number STRING OPTIONS(description = "Sender routing/transit number"),
  beneficiary_party_id STRING OPTIONS(description = "Tokenized receiver/beneficiary id"),
  beneficiary_account_token STRING OPTIONS(description = "Tokenized receiver account"),
  beneficiary_routing_number STRING OPTIONS(description = "Receiver routing/transit number"),

  -- Rail extension
  rail_schema_version STRING NOT NULL OPTIONS(description = "Version of rail_details_json contract, e.g. v1"),
  rail_details_json JSON NOT NULL OPTIONS(description = "Rail-specific attributes validated against versioned JSON schema"),
  dq_flags_json JSON OPTIONS(description = "Optional array/object of data-quality flags"),

  -- Schema and audit metadata
  schema_version STRING NOT NULL OPTIONS(description = "Unified schema contract version"),
  event_ts TIMESTAMP NOT NULL OPTIONS(description = "Source event timestamp"),
  ingestion_ts TIMESTAMP NOT NULL OPTIONS(description = "Ingestion timestamp in warehouse"),

  -- CDC metadata
  _cdc_sequence_id STRING NOT NULL OPTIONS(description = "Monotonic source sequence for deterministic ordering"),
  _cdc_operation STRING NOT NULL OPTIONS(description = "CDC op: I, U, D"),
  _cdc_timestamp TIMESTAMP NOT NULL OPTIONS(description = "Source change capture timestamp"),
  _cdc_source_system STRING NOT NULL OPTIONS(description = "Source app/system for CDC event"),
  _cdc_load_timestamp TIMESTAMP NOT NULL OPTIONS(description = "Landing/load timestamp in raw/bronze"),

  -- Not enforced constraints (metadata for optimizers and tooling)
  CONSTRAINT pk_unified_transactions PRIMARY KEY (transaction_id) NOT ENFORCED,
  CONSTRAINT uq_unified_source_cdc UNIQUE (tenant_id, source_system, source_transaction_id, _cdc_sequence_id) NOT ENFORCED
)
PARTITION BY DATE(transaction_ts)
CLUSTER BY tenant_id, payment_type, status
OPTIONS(
  description = "Unified payment transactions table for all rails. Canonical typed columns + JSON rail extension.",
  require_partition_filter = TRUE
);

