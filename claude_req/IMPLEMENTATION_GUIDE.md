# Unified Payment Schema Implementation Guide

**Date:** February 2026
**Status:** Ready for Phase 1 Implementation

---

## Quick Start: Key Changes to Current Schema

Your current SQL schema at `schemas/unified_payment_transactions.sql` is solid. Here are the **minimum critical additions** for a production unified schema:

### 1. Add Schema Versioning (1 column)

```sql
ALTER TABLE unified_payment_transactions
ADD COLUMN schema_version VARCHAR(10) NOT NULL DEFAULT '2.0.0';

ALTER TABLE unified_payment_transactions
ADD COLUMN source_system_version VARCHAR(100) NULL;
```

**Why:** Allows you to handle multiple source system versions simultaneously. When iPay upgrades, you'll know which transactions were created by which version.

---

### 2. Enhance Timeline Fields (2 columns)

```sql
ALTER TABLE unified_payment_transactions
ADD COLUMN requested_timestamp TIMESTAMP NULL;

ALTER TABLE unified_payment_transactions
ADD COLUMN acknowledged_timestamp TIMESTAMP NULL;
```

**Rename existing fields for clarity:**
- `initiated_timestamp` → `submitted_timestamp` (when sent to rail)
- `posted_timestamp` → `acknowledged_timestamp` (when rail acknowledges)
- Keep `settled_timestamp` as-is

**Why:** Distinguishes user intent, system submission, and settlement. Critical for SLAs and debugging.

---

### 3. Improve Party Tokenization

**Current (Too Much Exposed):**
```sql
originator_account_token VARCHAR(255) NULL,
originator_routing_number VARCHAR(255) NULL
```

**Improved (Fully Tokenized):**
```sql
originator_account_token VARCHAR(255) NULL COMMENT 'Tokenized account number, never raw data',
originator_account_type VARCHAR(50) NULL COMMENT 'Checking, Savings, etc.',
originator_routing_token VARCHAR(255) NULL COMMENT 'Tokenized routing number',
originator_country_code VARCHAR(2) NULL,
beneficiary_account_token VARCHAR(255) NULL COMMENT 'Tokenized account number, never raw data',
beneficiary_account_type VARCHAR(50) NULL COMMENT 'Checking, Savings, etc.',
beneficiary_routing_token VARCHAR(255) NULL COMMENT 'Tokenized routing number',
beneficiary_country_code VARCHAR(2) NULL
```

**Why:** Eliminates security exposure. Tokenization should be applied at source, not in transit.

---

### 4. Add Compliance Tracking

```sql
ALTER TABLE unified_payment_transactions
ADD COLUMN compliance_status VARCHAR(50) NULL
COMMENT 'APPROVED, FLAGGED, REJECTED, PENDING_REVIEW';

ALTER TABLE unified_payment_transactions
ADD COLUMN compliance_reasons JSONB NULL
COMMENT 'Array of {code, description, timestamp} for audit trail';

ALTER TABLE unified_payment_transactions
ADD COLUMN aml_screening_status VARCHAR(50) NULL
COMMENT 'PASSED, FAILED, INCONCLUSIVE, NOT_REQUIRED';

ALTER TABLE unified_payment_transactions
ADD COLUMN sanction_check_status VARCHAR(50) NULL
COMMENT 'PASSED, FAILED, INCONCLUSIVE, NOT_REQUIRED';

ALTER TABLE unified_payment_transactions
ADD COLUMN fraud_check_status VARCHAR(50) NULL
COMMENT 'PASSED, FLAGGED, BLOCKED, NOT_REQUIRED';
```

**Why:** Enables compliance audits without parsing JSON. Critical for regulatory reporting.

---

### 5. Add Fee Breakdown

```sql
ALTER TABLE unified_payment_transactions
ADD COLUMN fee_breakdown JSONB NULL
COMMENT 'Array of {type, amount, description, timestamp}';
```

**Example content:**
```json
[
  {
    "type": "PROCESSING_FEE",
    "amount": 0.50,
    "description": "ACH processing fee",
    "timestamp": "2026-02-15T14:30:00Z"
  },
  {
    "type": "EXPEDITE_FEE",
    "amount": 10.00,
    "description": "Same-day ACH surcharge",
    "timestamp": "2026-02-15T14:30:00Z"
  }
]
```

**Why:** Enables accurate reporting of revenue and cost allocation per transaction.

---

### 6. Reorganize Status Tracking

**Current:**
```sql
status VARCHAR(50) NOT NULL,
status_reason_code VARCHAR(50) NULL
```

**Improved:**
```sql
status VARCHAR(50) NOT NULL COMMENT 'INITIATED, SUBMITTED, ACKNOWLEDGED, SETTLED, FAILED, RETURNED',
status_detail JSONB NOT NULL COMMENT '{current_state, state_transition_timestamp, reason_code, reason_description}',
previous_status VARCHAR(50) NULL COMMENT 'For auditing status changes'
```

**Example status_detail:**
```json
{
  "current_state": "SETTLED",
  "state_transition_timestamp": "2026-02-16T09:00:00Z",
  "reason_code": "0000",
  "reason_description": "Successful transaction",
  "retry_count": 0,
  "retry_timestamps": []
}
```

**Why:** Provides full context for debugging. Current approach loses information.

---

## Updated SQL Schema (V2.0)

```sql
-- Unified Payment Transactions Table - Version 2.0
-- Incorporates best practices for tokenization, compliance, and auditability
CREATE TABLE unified_payment_transactions_v2 (
    -- Primary Key
    transaction_id VARCHAR(255) NOT NULL,

    -- Schema Management
    schema_version VARCHAR(10) NOT NULL DEFAULT '2.0.0',
    source_system VARCHAR(100) NOT NULL,
    source_system_version VARCHAR(100) NULL,
    source_transaction_id VARCHAR(255) NOT NULL,

    -- Tenant & Multi-Tenancy
    tenant_id VARCHAR(255) NOT NULL,

    -- Payment Type Classification
    payment_type VARCHAR(50) NOT NULL,
    payment_subtype VARCHAR(50) NULL,
    direction VARCHAR(20) NOT NULL,
    channel VARCHAR(50) NULL,

    -- Amount & Currency
    amount NUMERIC(18,2) NOT NULL,
    currency_code VARCHAR(3) NOT NULL DEFAULT 'USD',
    fee_amount NUMERIC(12,4) NULL,
    fee_breakdown JSONB NULL,

    -- Enhanced Timeline
    requested_timestamp TIMESTAMP NULL COMMENT 'When user initiates',
    submitted_timestamp TIMESTAMP NOT NULL COMMENT 'When sent to payment rail',
    acknowledged_timestamp TIMESTAMP NULL COMMENT 'When rail acknowledges',
    expected_settlement_timestamp TIMESTAMP NULL,
    posted_timestamp TIMESTAMP NULL COMMENT 'When posted to account',
    settled_timestamp TIMESTAMP NULL COMMENT 'When funds actually moved',
    transaction_date DATE NOT NULL,
    effective_date DATE NULL,
    settlement_date DATE NULL,

    -- Status & Lifecycle
    status VARCHAR(50) NOT NULL,
    previous_status VARCHAR(50) NULL,
    status_detail JSONB NOT NULL,

    -- Tokenized Party Information
    originator_party_id VARCHAR(255) NULL,
    originator_account_token VARCHAR(255) NULL,
    originator_account_type VARCHAR(50) NULL,
    originator_routing_token VARCHAR(255) NULL,
    originator_country_code VARCHAR(2) NULL,

    beneficiary_party_id VARCHAR(255) NULL,
    beneficiary_account_token VARCHAR(255) NULL,
    beneficiary_account_type VARCHAR(50) NULL,
    beneficiary_routing_token VARCHAR(255) NULL,
    beneficiary_country_code VARCHAR(2) NULL,

    -- Compliance & Risk
    compliance_status VARCHAR(50) NULL,
    compliance_reasons JSONB NULL,
    aml_screening_status VARCHAR(50) NULL,
    sanction_check_status VARCHAR(50) NULL,
    fraud_check_status VARCHAR(50) NULL,

    -- Payment Type Specific Fields
    payment_details JSONB NOT NULL,

    -- CDC Metadata
    _cdc_sequence_id VARCHAR(255) NOT NULL,
    _cdc_operation VARCHAR(1) NOT NULL,
    _cdc_timestamp TIMESTAMP NOT NULL,
    _cdc_source_system VARCHAR(100) NOT NULL,
    _cdc_load_timestamp TIMESTAMP NOT NULL,

    -- Audit Trail
    created_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(255) NULL,
    updated_timestamp TIMESTAMP NULL,
    updated_by VARCHAR(255) NULL,
    record_version INTEGER NOT NULL DEFAULT 1,

    PRIMARY KEY (transaction_id)
);

-- Comprehensive Indexes
CREATE INDEX idx_v2_tenant_id ON unified_payment_transactions_v2(tenant_id);
CREATE INDEX idx_v2_payment_type ON unified_payment_transactions_v2(payment_type);
CREATE INDEX idx_v2_status ON unified_payment_transactions_v2(status);
CREATE INDEX idx_v2_settlement_date ON unified_payment_transactions_v2(settlement_date);
CREATE INDEX idx_v2_source_system ON unified_payment_transactions_v2(source_system);
CREATE INDEX idx_v2_source_txn_id ON unified_payment_transactions_v2(source_transaction_id);
CREATE INDEX idx_v2_cdc_timestamp ON unified_payment_transactions_v2(_cdc_timestamp);
CREATE INDEX idx_v2_direction ON unified_payment_transactions_v2(direction);
CREATE INDEX idx_v2_compliance_status ON unified_payment_transactions_v2(compliance_status);
CREATE INDEX idx_v2_created_timestamp ON unified_payment_transactions_v2(created_timestamp);

-- JSONB Indexes for Common Queries
CREATE INDEX idx_v2_payment_details_gin ON unified_payment_transactions_v2 USING GIN (payment_details);
CREATE INDEX idx_v2_status_detail_gin ON unified_payment_transactions_v2 USING GIN (status_detail);
CREATE INDEX idx_v2_compliance_reasons_gin ON unified_payment_transactions_v2 USING GIN (compliance_reasons);

-- Composite Index for Common Query Pattern (tenant + status + date)
CREATE INDEX idx_v2_tenant_status_date ON unified_payment_transactions_v2(tenant_id, status, settlement_date DESC);

-- Check Constraints
ALTER TABLE unified_payment_transactions_v2
ADD CONSTRAINT chk_v2_payment_type
CHECK (payment_type IN ('ACH', 'WIRE', 'CARD', 'ZELLE', 'RTP', 'FEDNOW', 'CHECK', 'RDC', 'BILLPAY'));

ALTER TABLE unified_payment_transactions_v2
ADD CONSTRAINT chk_v2_direction
CHECK (direction IN ('INBOUND', 'OUTBOUND'));

ALTER TABLE unified_payment_transactions_v2
ADD CONSTRAINT chk_v2_amount_positive
CHECK (amount >= 0);

ALTER TABLE unified_payment_transactions_v2
ADD CONSTRAINT chk_v2_cdc_operation
CHECK (_cdc_operation IN ('I', 'U', 'D'));

ALTER TABLE unified_payment_transactions_v2
ADD CONSTRAINT chk_v2_status
CHECK (status IN ('INITIATED', 'SUBMITTED', 'ACKNOWLEDGED', 'SETTLED', 'FAILED', 'RETURNED', 'CANCELLED'));

-- Table Comment
COMMENT ON TABLE unified_payment_transactions_v2 IS
'Unified payment transactions across all rails. Schema version 2.0 with enhanced tokenization, compliance tracking, and audit trail.';
```

---

## Migration Path (Zero Downtime)

### Phase 1: Create V2 Table (no downtime)
```sql
-- Step 1: Create new table with V2 schema
CREATE TABLE unified_payment_transactions_v2 (...)

-- Step 2: Create CDC trigger that writes to BOTH tables
-- Modify existing CDC logic to insert into both v1 and v2
-- CDC continues writing to v1 until v2 is fully populated
```

### Phase 2: Backfill Historical Data
```sql
-- Step 1: Migrate data in batches (avoids locking)
INSERT INTO unified_payment_transactions_v2
SELECT
    transaction_id,
    '2.0.0' as schema_version,
    source_system,
    NULL as source_system_version,
    source_transaction_id,
    tenant_id,
    payment_type,
    NULL as payment_subtype,
    direction,
    channel,
    amount,
    currency_code,
    fee_amount,
    NULL as fee_breakdown,
    initiated_timestamp as submitted_timestamp,
    posted_timestamp as acknowledged_timestamp,
    NULL as expected_settlement_timestamp,
    initiated_timestamp as requested_timestamp,
    posted_timestamp,
    settled_timestamp,
    transaction_date,
    effective_date,
    settlement_date,
    status,
    NULL as previous_status,
    jsonb_build_object(
        'current_state', status,
        'state_transition_timestamp', COALESCE(settled_timestamp, posted_timestamp, initiated_timestamp),
        'reason_code', status_reason_code,
        'reason_description', '',
        'retry_count', 0
    ) as status_detail,
    NULL, NULL, NULL, NULL, NULL,
    NULL, NULL, NULL, NULL, NULL,
    'APPROVED' as compliance_status,
    NULL as compliance_reasons,
    'PASSED' as aml_screening_status,
    'PASSED' as sanction_check_status,
    'PASSED' as fraud_check_status,
    payment_details,
    _cdc_sequence_id,
    _cdc_operation,
    _cdc_timestamp,
    _cdc_source_system,
    _cdc_load_timestamp,
    created_timestamp,
    'migration' as created_by,
    updated_timestamp,
    updated_by,
    1 as record_version
FROM unified_payment_transactions
WHERE transaction_date >= '2026-01-01'
LIMIT 100000;

-- Repeat with different date ranges or transaction IDs until complete
-- Monitor progress: SELECT COUNT(*) FROM unified_payment_transactions_v2;
```

### Phase 3: Validation
```sql
-- Compare row counts
SELECT 'v1' as version, COUNT(*) as count FROM unified_payment_transactions
UNION ALL
SELECT 'v2' as version, COUNT(*) as count FROM unified_payment_transactions_v2;

-- Spot check data integrity
SELECT * FROM unified_payment_transactions_v2 LIMIT 10;
```

### Phase 4: Switch Over
```sql
-- Option A: If keeping both for backward compatibility
-- Update application layer to read from v2 (write to both temporarily)

-- Option B: If full migration
-- 1. Rename: unified_payment_transactions → unified_payment_transactions_legacy
-- 2. Rename: unified_payment_transactions_v2 → unified_payment_transactions
-- 3. Update CDC to write only to new table
```

---

## Implementation Priorities

### Must Have (Week 1)
- [ ] Schema versioning columns
- [ ] Enhanced timeline fields (requested, acknowledged)
- [ ] Compliance status fields
- [ ] Fee breakdown field

### Should Have (Week 2)
- [ ] Status detail restructuring
- [ ] Improved party tokenization (add account_type, country)
- [ ] Additional indexes
- [ ] Migration scripts

### Nice to Have (Week 3+)
- [ ] Event sequence tracking (separate table)
- [ ] ISO 20022 mapping layer
- [ ] JSON schema validation
- [ ] Schema registry service

---

## Testing Checklist

Before deploying to production:

```bash
# 1. Schema Validation
- [ ] All columns have comments
- [ ] All indexes have documented purpose
- [ ] Check constraints are comprehensive
- [ ] JSONB column paths are documented

# 2. Data Quality
- [ ] Tokenization applied correctly (no raw account numbers in logs)
- [ ] Status transitions are valid
- [ ] Timestamps are in correct order (requested < submitted < settled)
- [ ] Amounts are non-negative

# 3. Performance
- [ ] Query plan shows index usage
- [ ] 1M row table scans in < 500ms
- [ ] JSONB queries use index

# 4. Backward Compatibility
- [ ] Legacy application queries still work
- [ ] V1 to V2 migration completes in acceptable time
- [ ] No data loss during migration

# 5. CDC Integration
- [ ] CDC triggers write to new table correctly
- [ ] _cdc_* fields populated accurately
- [ ] Sequence IDs are monotonic
```

---

## Key Metrics to Track

Once implemented, monitor these metrics:

```sql
-- Transaction Settlement SLA Compliance
SELECT
    payment_type,
    ROUND(AVG(EXTRACT(EPOCH FROM (settled_timestamp - submitted_timestamp))/3600), 2) as avg_hours_to_settle,
    PERCENTILE_CONT(0.95) WITHIN GROUP (
        ORDER BY EXTRACT(EPOCH FROM (settled_timestamp - submitted_timestamp))
    )/3600 as p95_hours
FROM unified_payment_transactions_v2
WHERE settled_timestamp IS NOT NULL
  AND settlement_date = CURRENT_DATE - 1
GROUP BY payment_type;

-- Compliance Status Distribution
SELECT
    payment_type,
    compliance_status,
    COUNT(*) as count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY payment_type), 2) as pct
FROM unified_payment_transactions_v2
WHERE settlement_date >= CURRENT_DATE - 30
GROUP BY payment_type, compliance_status;

-- Fee Revenue by Payment Type
SELECT
    payment_type,
    SUM(fee_amount) as total_fees,
    AVG(fee_amount) as avg_fee,
    COUNT(*) as transaction_count
FROM unified_payment_transactions_v2
WHERE settlement_date >= CURRENT_DATE - 30
GROUP BY payment_type
ORDER BY total_fees DESC;
```

---

## Next Steps

1. **Review** this document with your data architecture team
2. **Prioritize** which changes are critical vs. nice-to-have
3. **Schedule** implementation phases around your CDC release cycle
4. **Create** parallel test environment with V2 schema
5. **Plan** migration strategy (decide on v1 retention vs. full cutover)
6. **Monitor** post-deployment metrics for 30 days

---

## Questions?

Key decision points to discuss with stakeholders:

1. **Backward Compatibility:** Keep v1 table running alongside v2, or full migration?
2. **Timeline:** Can you afford schema changes now, or schedule for next major release?
3. **Tokenization:** Are source systems already tokenizing, or is that a separate project?
4. **Compliance Requirements:** Any regulatory requirements affecting compliance status tracking?
5. **Reporting:** Who needs visibility into settlement SLAs, compliance status, fee breakdown?

