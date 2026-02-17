# Schema Comparison: V1 (Current) vs V2 (Recommended)

---

## Side-by-Side Field Comparison

### Universal Fields (Present in All Payment Types)

| Category | V1 Field Name | V1 Type | V2 Field Name | V2 Type | Change | Reason |
|----------|---------------|---------|---------------|---------|--------|--------|
| **Schema Management** | (none) | | schema_version | VARCHAR(10) | NEW | Version tracking for migrations |
| | | | source_system_version | VARCHAR(100) | NEW | Handle source system upgrades |
| **Payment ID** | transaction_id | VARCHAR(255) | transaction_id | VARCHAR(255) | SAME | ✅ |
| | source_transaction_id | VARCHAR(255) | source_transaction_id | VARCHAR(255) | SAME | ✅ |
| **Tenant** | tenant_id | VARCHAR(255) | tenant_id | VARCHAR(255) | SAME | ✅ |
| **Classification** | payment_type | VARCHAR(50) | payment_type | VARCHAR(50) | SAME | ✅ |
| | (none) | | payment_subtype | VARCHAR(50) | NEW | More granular classification (ACH_CREDIT vs ACH_DEBIT) |
| **Direction** | direction | VARCHAR(20) | direction | VARCHAR(20) | SAME | ✅ |
| | channel | VARCHAR(50) | channel | VARCHAR(50) | SAME | ✅ |
| **Amount** | amount | NUMERIC(18,2) | amount | NUMERIC(18,2) | SAME | ✅ |
| | currency_code | VARCHAR(3) | currency_code | VARCHAR(3) | SAME | ✅ |
| | fee_amount | NUMERIC(12,4) | fee_amount | NUMERIC(12,4) | SAME | ✅ |
| | (none) | | fee_breakdown | JSONB | NEW | Itemized fees for revenue analysis |
| **Timeline** | transaction_date | DATE | transaction_date | DATE | SAME | ✅ |
| | effective_date | DATE | effective_date | DATE | SAME | ✅ |
| | settlement_date | DATE | settlement_date | DATE | SAME | ✅ |
| | initiated_timestamp | TIMESTAMP | submitted_timestamp | TIMESTAMP | RENAMED | Clearer: when sent to rail, not when created |
| | (none) | | requested_timestamp | TIMESTAMP | NEW | When user initiates (before submission) |
| | posted_timestamp | TIMESTAMP | acknowledged_timestamp | TIMESTAMP | RENAMED | Clearer: when rail acknowledges receipt |
| | (none) | | expected_settlement_timestamp | TIMESTAMP | NEW | For SLA tracking and forecasting |
| | settled_timestamp | TIMESTAMP | settled_timestamp | TIMESTAMP | SAME | ✅ |
| **Status** | status | VARCHAR(50) | status | VARCHAR(50) | SAME | ✅ |
| | status_reason_code | VARCHAR(50) | (removed) | | REMOVED | Integrated into status_detail |
| | (none) | | previous_status | VARCHAR(50) | NEW | Audit trail for status transitions |
| | (none) | | status_detail | JSONB | NEW | Rich context: state, timestamp, reason code, description |
| **Parties** | originator_name | VARCHAR(255) | (removed) | | REMOVED | PII exposure risk |
| | originator_account_token | VARCHAR(255) | originator_account_token | VARCHAR(255) | SAME | ✅ |
| | (none) | | originator_account_type | VARCHAR(50) | NEW | Checking/Savings/etc for richer context |
| | originator_routing_number | VARCHAR(255) | originator_routing_token | VARCHAR(255) | RENAMED | Now tokenized instead of raw |
| | (none) | | originator_country_code | VARCHAR(2) | NEW | For international payment support |
| | beneficiary_name | VARCHAR(255) | (removed) | | REMOVED | PII exposure risk |
| | beneficiary_account_token | VARCHAR(255) | beneficiary_account_token | VARCHAR(255) | SAME | ✅ |
| | (none) | | beneficiary_account_type | VARCHAR(50) | NEW | Checking/Savings/etc for richer context |
| | beneficiary_routing_number | VARCHAR(255) | beneficiary_routing_token | VARCHAR(255) | RENAMED | Now tokenized instead of raw |
| | (none) | | beneficiary_country_code | VARCHAR(2) | NEW | For international payment support |
| **Compliance** | (none) | | compliance_status | VARCHAR(50) | NEW | APPROVED, FLAGGED, REJECTED, PENDING_REVIEW |
| | (none) | | compliance_reasons | JSONB | NEW | Array of {code, description, timestamp} |
| | (none) | | aml_screening_status | VARCHAR(50) | NEW | PASSED, FAILED, INCONCLUSIVE, NOT_REQUIRED |
| | (none) | | sanction_check_status | VARCHAR(50) | NEW | PASSED, FAILED, INCONCLUSIVE, NOT_REQUIRED |
| | (none) | | fraud_check_status | VARCHAR(50) | NEW | PASSED, FLAGGED, BLOCKED, NOT_REQUIRED |
| **Type-Specific** | payment_details | JSONB | payment_details | JSONB | SAME | ✅ Improved structure per type |
| **CDC Metadata** | _cdc_sequence_id | VARCHAR(255) | _cdc_sequence_id | VARCHAR(255) | SAME | ✅ |
| | _cdc_operation | VARCHAR(1) | _cdc_operation | VARCHAR(1) | SAME | ✅ |
| | _cdc_timestamp | TIMESTAMP | _cdc_timestamp | TIMESTAMP | SAME | ✅ |
| | _cdc_source_system | VARCHAR(100) | _cdc_source_system | VARCHAR(100) | SAME | ✅ |
| | _cdc_load_timestamp | TIMESTAMP | _cdc_load_timestamp | TIMESTAMP | SAME | ✅ |
| **Audit** | created_timestamp | TIMESTAMP | created_timestamp | TIMESTAMP | SAME | ✅ |
| | (none) | | created_by | VARCHAR(255) | NEW | Who initiated the transaction |
| | updated_timestamp | TIMESTAMP | updated_timestamp | TIMESTAMP | SAME | ✅ |
| | (none) | | updated_by | VARCHAR(255) | NEW | Who last modified |
| | (none) | | record_version | INTEGER | NEW | For optimistic locking |

---

## Data Type Improvements

### Timeline Clarity

**V1 Problem:**
```
initiated_timestamp  → Ambiguous. Does this mean user action or system submission?
posted_timestamp     → Is this when account was debited or when rail acknowledged?
settled_timestamp    → When funds moved
```

**V2 Solution:**
```
requested_timestamp         → User clicks "Send Money" at 14:30:00
submitted_timestamp         → System sends to ACH rail at 14:30:15
acknowledged_timestamp      → Rail confirms receipt at 14:30:30
expected_settlement_timestamp → Predicted settlement at 16:30:00
settled_timestamp           → Funds moved at 16:30:00
```

**Benefit:** Precise SLA tracking. You can now calculate:
- How long does your system take to submit after user request? (submitted - requested)
- How long does the rail take to acknowledge? (acknowledged - submitted)
- Did we meet expected settlement? (settled vs expected)

---

### Status Tracking

**V1 Problem:**
```json
{
  "status": "SETTLED",
  "status_reason_code": "0000"
}
```
Information is lost. What timestamp? What description? When did the transition happen?

**V2 Solution:**
```json
{
  "status": "SETTLED",
  "previous_status": "ACKNOWLEDGED",
  "status_detail": {
    "current_state": "SETTLED",
    "state_transition_timestamp": "2026-02-16T09:00:00Z",
    "reason_code": "0000",
    "reason_description": "Successful transaction",
    "retry_count": 0,
    "retry_timestamps": []
  }
}
```

**Benefit:** Complete audit trail. Debugging becomes forensic quality.

---

### Party Information Security

**V1 Approach:**
```sql
originator_name VARCHAR(255)              -- Stores PII directly
originator_account_token VARCHAR(255)     -- Account number (should be token)
originator_routing_number VARCHAR(255)    -- Raw routing number exposed
```

**Problems:**
- PII (names) stored in transaction logs
- Routing numbers not tokenized (security risk)
- Auditors see unencrypted sensitive data
- Violates principle of least privilege

**V2 Approach:**
```sql
originator_account_token VARCHAR(255)     -- Tokenized account number
originator_account_type VARCHAR(50)       -- "CHECKING" or "SAVINGS" (no PII)
originator_routing_token VARCHAR(255)     -- Tokenized routing number
originator_country_code VARCHAR(2)        -- "US" (aggregate context, no PII)
-- originator_name intentionally removed
```

**Benefit:** PCI/PII compliance. Tokenization vault holds the mapping, not your transaction log.

---

### Compliance Reporting

**V1 Approach:**
```
No compliance fields → Must query external systems or parse JSON
```

**V2 Approach:**
```sql
compliance_status VARCHAR(50)           -- Explicit status
aml_screening_status VARCHAR(50)        -- AML result
sanction_check_status VARCHAR(50)       -- Sanction screening result
fraud_check_status VARCHAR(50)          -- Fraud detection result
compliance_reasons JSONB                -- Details with timestamps
```

**Benefits:**
- Regulatory reporting is a simple SQL query
- No need to parse nested JSON
- Clear audit trail with timestamps
- Can index and alert on compliance issues
- Supports regulatory investigations

**Example Query:**
```sql
-- Monthly compliance report for examiners
SELECT
    payment_type,
    compliance_status,
    aml_screening_status,
    sanction_check_status,
    COUNT(*) as transaction_count,
    COUNT(CASE WHEN compliance_status = 'FLAGGED' THEN 1 END) as flagged_count
FROM unified_payment_transactions_v2
WHERE settlement_date >= DATE_TRUNC('month', CURRENT_DATE)
GROUP BY payment_type, compliance_status, aml_screening_status, sanction_check_status;
```

---

### Fee Transparency

**V1 Approach:**
```json
{
  "amount": 1500.00,
  "fee_amount": 0.50
}
```
Can't tell why the fee was charged or break down by component.

**V2 Approach:**
```json
{
  "amount": 1500.00,
  "fee_amount": 10.50,
  "fee_breakdown": [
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
}
```

**Benefit:** P&L analysis. Which products are profitable? Which customers are subsidizing others?

```sql
-- Revenue analysis by fee type
SELECT
    jsonb_array_elements(fee_breakdown)->>'type' as fee_type,
    SUM((jsonb_array_elements(fee_breakdown)->>'amount')::NUMERIC) as total_revenue
FROM unified_payment_transactions_v2
WHERE settlement_date >= DATE_TRUNC('month', CURRENT_DATE)
GROUP BY fee_type;
```

---

## Migration Complexity

| Change | Complexity | Time | Impact |
|--------|-----------|------|--------|
| Add schema_version | Very Low | < 1 min | All queries benefit immediately |
| Add timeline fields | Low | < 5 mins | Requires app code updates, non-breaking |
| Improve tokenization | Low | < 5 mins | Requires vault integration confirmation |
| Status detail restructuring | Medium | < 15 mins | Requires app code parsing change |
| Remove names, add tokens | Medium | < 15 mins | May require data scrubbing |
| Add compliance fields | Low | < 5 mins | Populate from external systems |
| Add fee breakdown | Low | < 5 mins | Requires source system integration |

**Total Implementation Time:** 2-3 weeks (with phasing and parallel development)

---

## Query Impact Examples

### Example 1: Settlement SLA Reporting

**V1:**
```sql
-- Hard to calculate actual SLA because timeline is ambiguous
SELECT
    payment_type,
    COUNT(*) as count,
    AVG(EXTRACT(EPOCH FROM (settled_timestamp - initiated_timestamp))/3600) as avg_hours
FROM unified_payment_transactions
WHERE settlement_date >= CURRENT_DATE - 30
GROUP BY payment_type;
-- Problem: "initiated_timestamp" could be user request OR system submission
```

**V2:**
```sql
-- Crystal clear SLA tracking
SELECT
    payment_type,
    COUNT(*) as count,
    AVG(EXTRACT(EPOCH FROM (settled_timestamp - submitted_timestamp))/3600) as avg_hours_to_settle,
    AVG(EXTRACT(EPOCH FROM (acknowledged_timestamp - submitted_timestamp))/3600) as avg_hours_to_acknowledge
FROM unified_payment_transactions_v2
WHERE settlement_date >= CURRENT_DATE - 30
GROUP BY payment_type;
```

---

### Example 2: Compliance Audits

**V1:**
```sql
-- Would need to query external systems and correlate
SELECT COUNT(*) FROM unified_payment_transactions
WHERE settlement_date >= CURRENT_DATE - 90;
-- No way to report on compliance screening results
```

**V2:**
```sql
-- Complete compliance picture in single query
SELECT
    payment_type,
    compliance_status,
    aml_screening_status,
    sanction_check_status,
    fraud_check_status,
    COUNT(*) as count
FROM unified_payment_transactions_v2
WHERE settlement_date >= CURRENT_DATE - 90
GROUP BY payment_type, compliance_status, aml_screening_status, sanction_check_status, fraud_check_status
ORDER BY payment_type, compliance_status;
```

---

### Example 3: Revenue Analysis

**V1:**
```sql
-- Simple fee total, no breakdown
SELECT
    payment_type,
    SUM(fee_amount) as total_fees
FROM unified_payment_transactions
WHERE settlement_date >= CURRENT_DATE - 30
GROUP BY payment_type;
```

**V2:**
```sql
-- Granular fee analysis
SELECT
    payment_type,
    jsonb_array_elements(fee_breakdown)->>'type' as fee_type,
    COUNT(*) as transaction_count,
    SUM((jsonb_array_elements(fee_breakdown)->>'amount')::NUMERIC) as revenue,
    ROUND(AVG((jsonb_array_elements(fee_breakdown)->>'amount')::NUMERIC), 2) as avg_fee
FROM unified_payment_transactions_v2
WHERE settlement_date >= CURRENT_DATE - 30
GROUP BY payment_type, jsonb_array_elements(fee_breakdown)->>'type'
ORDER BY payment_type, revenue DESC;
```

---

## Summary: What You Gain

| Capability | V1 | V2 |
|-----------|----|----|
| Settlement SLA tracking | ❌ (ambiguous) | ✅ (precise) |
| Compliance reporting | ❌ (external systems) | ✅ (native) |
| Revenue analysis | ❌ (aggregate only) | ✅ (itemized) |
| PII security | ❌ (exposed) | ✅ (tokenized) |
| Status audit trail | ❌ (single snapshot) | ✅ (full history) |
| Schema versioning | ❌ | ✅ |
| Multi-rail readiness | ✅ | ✅ (better) |
| ISO 20022 alignment | ⚠️ (implicit) | ✅ (explicit) |

---

## Recommended Rollout

**Phase 1 (Week 1):** Add non-breaking columns
- schema_version
- payment_subtype
- requested_timestamp
- acknowledged_timestamp
- expected_settlement_timestamp
- compliance_status fields
- fee_breakdown

**Phase 2 (Week 2):** Update application logic
- Parse status_detail instead of status_reason_code
- Populate compliance fields from external systems
- Calculate fee_breakdown from charge data

**Phase 3 (Week 3):** Data cleanup and validation
- Scrub PII from existing records
- Backfill tokenized routing numbers
- Validate all new fields are populated

**Phase 4 (Ongoing):** Monitor and optimize
- Track new SLAs via timeline fields
- Monitor compliance reporting accuracy
- Validate fee breakdown reconciliation

