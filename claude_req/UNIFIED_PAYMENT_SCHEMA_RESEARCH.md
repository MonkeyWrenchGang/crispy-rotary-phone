# Unified Payment Schema Design: Best Practices & Research

**Date:** February 2026
**Purpose:** Research findings and best practices for creating a unified payment schema across all Jack Henry payment types

---

## Executive Summary

This document synthesizes current industry best practices (2025-2026) with your existing payment infrastructure across 8 payment types (ACH, Wire, Card, Check/RDC, Zelle, RTP, FedNow, Bill Pay). The goal is to create a unified schema that:

1. **Normalizes heterogeneous data** across different payment rails into a single, queryable structure
2. **Maintains type-specific nuances** through extensible design patterns
3. **Scales with future payment innovations** (including instant payments, CBDCs, and emerging rails)
4. **Complies with regulatory and industry standards** (ISO 20022, PCI DSS, NACHA)
5. **Enables efficient querying** without sacrificing data fidelity

---

## Industry Best Practices (2025-2026)

### 1. Unified Payment Intent Model

**Best Practice:** Start with a universal payment intent that abstracts the core payment concept, then layer rail-specific details.

**Why:** Reduces cognitive load on developers and creates a single source of truth for payment semantics.

**Key Principle:**
- Universal layer: What, who, when, how much, status
- Rail-specific layer: Protocol-specific requirements, settlement details, compliance data
- State machines: Define allowed transitions for different payment types

---

### 2. Schema Design Principles

#### A. Backward Compatibility & Versioning
- Use semantic versioning: MAJOR.MINOR.PATCH
- MAJOR: Breaking changes
- MINOR: New optional fields
- PATCH: Bug fixes
- Include `schema_version` in every transaction record
- Design for forward compatibility (ignore unknown fields in consumers)

#### B. Self-Describing Schemas
- When a system fetches your schema, it should understand:
  - What payment type it represents
  - What version
  - What fields are required vs. optional
  - Validation rules for each field
  - Field-level compliance labels (PCI/PII)

#### C. Composition Over Inheritance
- Define reusable field groups (`PartyDetails`, `TimelineDetails`, `FeeBreakdown`)
- Compose unified schema from these groups + type-specific fields
- Enables DRY (Don't Repeat Yourself) in schema management

---

### 3. Tokenization & Security First

**2026 Standard:** Token-first infrastructure is now default for new payment systems.

**Key Concepts:**
- **Tokenization:** Replace sensitive data (account numbers, card numbers) with tokens that reference encrypted values
- **Payment Account Reference (PAR):** Single reference that connects multiple transactions across channels back to underlying account
- **Network Tokens:** Payment processor provides token valid across multiple merchants
- **Vault Integration:** Separate schema for tokenized storage (not in transaction schema)

**Schema Implication:** Never store raw account/card data in transaction records. Use token references only.

---

### 4. Field Standardization & Data Richness

**2026 Finding:** Data standardization enables:
- Faster transaction matching and reconciliation
- Better fraud detection
- Clearer reporting and analysis
- Regulatory compliance automation

**Approach:**
- Define canonical field values (ISO standards where applicable)
- Use lookup tables for enumerations
- Include field-level metadata (required, nullable, constraints)
- Support both raw source values and normalized canonical values

---

### 5. Multi-Rail Readiness Architecture

**Key Pattern:** Design as if you'll add 5 new rails next year.

**Structure:**
```
Payment Intent (Universal Layer)
    ├── Party Details
    ├── Amount & Currency
    ├── Timeline
    ├── Status & Lifecycle
    └── Rail-Specific Details
            ├── Rail Type (ACH | WIRE | CARD | etc.)
            ├── Rail Protocol Details
            ├── Settlement Information
            └── Compliance Data
```

This allows:
- Adding new rails without redesigning core schema
- Consistent querying across rails
- Clear separation of concerns

---

### 6. ISO 20022 Alignment

**Context:** ISO 20022 is the global standard for financial messaging.

**Key Insights from ISO 20022:**
- Three-layer approach: Business Model → Logical Messages → Physical Syntax
- Supports both XML and JSON representations
- Defines reusable business concepts (InterbankSettlementAmount, etc.)
- Rich data structures reduce manual intervention and improve automation

**JHBI Approach:**
- Don't require full ISO 20022 compliance (too verbose for all use cases)
- Adopt ISO 20022 *principles* and *concepts*
- Map key ISO fields where they exist (FI identification, settlement dates, etc.)
- Support ISO 20022 as one possible input/output format

---

### 7. Event-Based Architecture

**Best Practice:** Model transactions as immutable event sequences.

**Benefits:**
- Natural CDC (Change Data Capture) alignment
- Supports event sourcing patterns
- Clear audit trails
- Enables replay/replay-ability for analysis

**Schema Addition:**
```json
{
  "transaction_id": "...",
  "events": [
    {
      "event_id": "evt_001",
      "event_type": "INITIATED",
      "timestamp": "2026-02-15T14:30:00Z",
      "details": { ... }
    },
    {
      "event_id": "evt_002",
      "event_type": "ROUTED",
      "timestamp": "2026-02-15T14:30:15Z",
      "details": { "selected_rail": "ACH", "reason": "..." }
    },
    {
      "event_id": "evt_003",
      "event_type": "SETTLED",
      "timestamp": "2026-02-15T16:30:00Z",
      "details": { "settlement_amount": 100.00 }
    }
  ]
}
```

---

## Your Current Infrastructure Assessment

### Existing Strengths

From `/schemas/unified_payment_transactions.sql`:
✓ **Unified table approach** - Single table for all types (good scalability)
✓ **JSONB for type-specific fields** - PostgreSQL JSONB provides flexibility
✓ **CDC metadata** - `_cdc_*` fields enable change tracking
✓ **Common field standardization** - Direction, amount, currency, parties
✓ **Comprehensive indexing** - Good query performance strategy
✓ **Multi-tenant isolation** - `tenant_id` enables FI-level segregation

### Recommendations for Enhancement

1. **Add Schema Versioning**
   - Add `schema_version` VARCHAR(10) column
   - Track which source system version created this record
   - Enables backward compatibility when sources upgrade

2. **Enhance Tokenization**
   - Replace account numbers with `originator_account_token`, `beneficiary_account_token`
   - Add `token_type` field (e.g., 'NETWORK_TOKEN', 'NETWORK_REFERENCE_DATA')
   - Consider separate `party_details_token` instead of individual name/number fields

3. **Improve Timeline Clarity**
   - Rename to clearly separate:
     - `requested_datetime` - when user initiates
     - `submitted_datetime` - when system submits to rail
     - `acknowledged_datetime` - when rail acknowledges receipt
     - `settled_datetime` - when funds move
   - Add `expected_settlement_datetime` for forward-looking visibility

4. **Add Status Lifecycle Events**
   - Move from single `status` to event sequence
   - Include `status_reason_code` with structured reason objects
   - Track rejection codes and retry information

5. **Enhance Payment Details Structure**
   - Define fixed JSON schema for each payment type
   - Version the JSON schemas independently from database schema
   - Include validation schema as metadata

6. **Add Compliance Fields**
   - `compliance_status` - APPROVED, FLAGGED, REJECTED
   - `compliance_reasons` - array of structured reasons
   - `compliance_metadata` - JSON for sanction screening, AML, etc.

---

## Recommended Unified Schema Structure

### Level 1: Universal Payment Fields (Required for all types)

```json
{
  "transaction_id": "txn_jh_20260215_001",
  "tenant_id": "fi_12345",
  "schema_version": "2.0.0",

  "payment_type": "ACH",
  "payment_subtype": "ACH_CREDIT",
  "source_system": "ipay",
  "source_transaction_id": "ipay_txn_123456",

  "direction": "OUTBOUND",
  "channel": "ONLINE",

  "amount": 1500.00,
  "currency_code": "USD",
  "fee_amount": 0.00,
  "fee_breakdown": [
    { "type": "PROCESSING_FEE", "amount": 0.00 },
    { "type": "EXPEDITE_FEE", "amount": 0.00 }
  ],

  "status": "SETTLED",
  "status_detail": {
    "current_state": "SETTLED",
    "state_transition_timestamp": "2026-02-15T16:30:00Z",
    "reason_code": "0000",
    "reason_description": "Successful transaction"
  },

  "timeline": {
    "requested_datetime": "2026-02-15T14:30:00Z",
    "submitted_datetime": "2026-02-15T14:30:15Z",
    "acknowledged_datetime": "2026-02-15T14:30:30Z",
    "expected_settlement_datetime": "2026-02-16T09:00:00Z",
    "settled_datetime": "2026-02-16T09:00:00Z",
    "transaction_date": "2026-02-15",
    "effective_date": "2026-02-15",
    "settlement_date": "2026-02-16"
  },

  "originating_party": {
    "party_id": "party_orig_001",
    "party_type": "ACCOUNT",
    "identifier_type": "ACCOUNT_TOKEN",
    "identifier_value": "tok_acc_9876543210",
    "name": null,
    "routing_number_token": "tok_rtn_0121000248",
    "country_code": "US"
  },

  "beneficiary_party": {
    "party_id": "party_ben_001",
    "party_type": "ACCOUNT",
    "identifier_type": "ACCOUNT_TOKEN",
    "identifier_value": "tok_acc_1234567890",
    "name": null,
    "routing_number_token": "tok_rtn_0121000248",
    "country_code": "US"
  },

  "compliance": {
    "status": "APPROVED",
    "aml_screening_status": "PASSED",
    "sanction_check_status": "PASSED",
    "fraud_check_status": "PASSED",
    "flags": []
  },

  "payment_details": {
    "payment_type": "ACH",
    "ach_trace_number": "000111000001",
    "ach_batch_number": "000001",
    "entry_class_code": "PPD",
    "sec_code": "PPD",
    "standard_entry_class_name": "Prearranged Payment and Deposit",
    "debit_credit_indicator": "CREDIT",
    "ach_effective_entry_date": "2026-02-16",
    "return_details": {
      "is_returned": false,
      "return_code": null,
      "return_reason": null,
      "return_datetime": null
    },
    "addenda_records": []
  },

  "cdc_metadata": {
    "cdc_sequence_id": "cdc_seq_20260215_001",
    "cdc_operation": "I",
    "cdc_timestamp": "2026-02-15T14:30:00Z",
    "cdc_source_system": "ipay",
    "cdc_load_timestamp": "2026-02-15T14:30:10Z"
  },

  "audit": {
    "created_datetime": "2026-02-15T14:30:00Z",
    "created_by": "system",
    "updated_datetime": null,
    "updated_by": null,
    "record_version": 1
  }
}
```

---

### Level 2: Payment Type Specific Details

#### ACH Transactions
```json
{
  "payment_details": {
    "payment_type": "ACH",
    "standard_entry_class_code": "PPD",
    "transaction_type": "CREDIT",
    "ach_trace_number": "000111000001",
    "batch_number": "000001",
    "file_id": "20260215001",
    "settlement_bank_routing": "021000021",
    "return_details": {
      "is_returned": false,
      "return_code": null,
      "return_reason": null,
      "return_datetime": null,
      "original_trace_number": null
    },
    "addenda_records": [
      {
        "type": "PPD",
        "sequence": 1,
        "data": "Invoice 12345"
      }
    ],
    "same_day": false,
    "tentative": false
  }
}
```

#### Wire Transactions
```json
{
  "payment_details": {
    "payment_type": "WIRE",
    "wire_type": "DOMESTIC",
    "fed_reference_number": "ABCD1234567890",
    "receiving_bank_routing": "021000021",
    "receiving_bank_name": "Bank of America",
    "beneficiary_bank_routing": "021000021",
    "beneficiary_bank_name": "Wells Fargo",
    "intermediary_bank_routing": null,
    "sender_to_receiver_information": "Payment for Invoice #12345",
    "charges_borne_by": "SENDER",
    "exchange_rate": null,
    "foreign_amount": null,
    "foreign_currency": null,
    "purpose_code": "PAMT",
    "regulatory_reporting_code": null
  }
}
```

#### Card Transactions
```json
{
  "payment_details": {
    "payment_type": "CARD",
    "card_type": "DEBIT",
    "card_brand": "VISA",
    "card_last_four": "****1234",
    "card_token": "tok_card_xyz789",
    "auth_code": "123456",
    "merchant_category_code": "5411",
    "merchant_name": "GROCERY STORE",
    "transaction_reference": "ref_12345678",
    "card_present": false,
    "card_entry_mode": "ECOMMERCE",
    "mcc": "5411",
    "issuer_response_code": "00",
    "issuer_response_text": "Approved",
    "acquirer_reference": "acq_ref_001"
  }
}
```

#### Zelle Transactions
```json
{
  "payment_details": {
    "payment_type": "ZELLE",
    "zelle_reference_id": "zl_ref_12345",
    "request_for_payment_id": null,
    "request_for_payment_status": null,
    "transaction_status": "COMPLETED",
    "network_reference": "zl_net_ref_001",
    "proxy_value": null,
    "proxy_type": null
  }
}
```

#### RTP (Real-Time Payments)
```json
{
  "payment_details": {
    "payment_type": "RTP",
    "rtp_identification": "rtp_id_20260215_001",
    "instructing_agent_routing": "021000021",
    "instructed_agent_routing": "021000248",
    "clearing_system_reference": "rtp_clear_ref_001",
    "rtp_status": "ACCEPTED",
    "payer_information": {
      "name": null,
      "identification": "tok_id_001"
    },
    "payee_information": {
      "name": null,
      "identification": "tok_id_002"
    },
    "remittance_information": "Payment for services",
    "purpose_code": "PAMT"
  }
}
```

#### FedNow Transactions
```json
{
  "payment_details": {
    "payment_type": "FEDNOW",
    "fednow_identification": "fn_id_20260215_001",
    "instructing_agent_routing": "021000021",
    "instructed_agent_routing": "021000248",
    "network_reference": "fn_net_ref_001",
    "fednow_status": "DELIVERED",
    "requested_execution_date": "2026-02-15",
    "remittance_information": "Immediate payment",
    "purpose_code": "PAMT",
    "ultimate_debtor": null,
    "ultimate_creditor": null
  }
}
```

#### Check Transactions
```json
{
  "payment_details": {
    "payment_type": "CHECK",
    "check_number": "001234",
    "check_routing_number": "021000021",
    "check_account_number_token": "tok_check_acc_001",
    "payee_name": null,
    "check_amount": 250.00,
    "check_date": "2026-02-15",
    "memo": "Rent Payment",
    "processing_status": "CLEARED",
    "clearing_amount": 250.00,
    "clearing_date": "2026-02-17",
    "endorse_details": null,
    "truncation_status": "TRUNCATED"
  }
}
```

#### RDC (Remote Deposit Capture)
```json
{
  "payment_details": {
    "payment_type": "RDC",
    "rdc_batch_id": "rdc_batch_20260215_001",
    "rdc_sequence_number": "001",
    "check_front_image_id": "img_front_001",
    "check_back_image_id": "img_back_001",
    "check_number": "001234",
    "check_routing": "021000021",
    "check_account_token": "tok_check_acc_001",
    "check_amount": 500.00,
    "deposit_date": "2026-02-15",
    "image_quality_score": 95,
    "micr_data": "021000021|001234|123456789",
    "micr_verification_status": "VERIFIED",
    "exception_codes": []
  }
}
```

#### Bill Pay Transactions
```json
{
  "payment_details": {
    "payment_type": "BILLPAY",
    "bill_pay_reference": "bp_ref_20260215_001",
    "biller_id": "biller_12345",
    "biller_name": "Electric Company",
    "biller_account_number_token": "tok_biller_acc_001",
    "payment_method": "ACH",
    "delivery_method": "ELECTRONIC",
    "scheduled_delivery_date": "2026-02-20",
    "actual_delivery_date": "2026-02-20",
    "bill_reference_number": "bill_ref_001",
    "amount": 125.50,
    "transaction_status": "COMPLETED",
    "recurring_details": {
      "is_recurring": false,
      "frequency": null,
      "end_date": null,
      "occurrence_number": null
    }
  }
}
```

---

## JSON Schema Validation

For each payment type, maintain a separate JSON Schema:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "https://jhbi.example.com/schemas/payment-details/ach/v2.0.0",
  "title": "ACH Payment Details Schema",
  "description": "Validation schema for ACH-specific payment details",
  "version": "2.0.0",
  "type": "object",
  "required": [
    "payment_type",
    "standard_entry_class_code",
    "transaction_type",
    "ach_trace_number"
  ],
  "properties": {
    "payment_type": {
      "const": "ACH",
      "description": "Payment type identifier"
    },
    "standard_entry_class_code": {
      "type": "string",
      "enum": ["PPD", "CCD", "WEB", "TEL", "CTX", "IAT"],
      "description": "NACHA standard entry class code"
    },
    "transaction_type": {
      "type": "string",
      "enum": ["CREDIT", "DEBIT"],
      "description": "Credit (push) or Debit (pull)"
    },
    "ach_trace_number": {
      "type": "string",
      "pattern": "^\\d{15}$",
      "description": "15-digit ACH trace number"
    },
    "return_details": {
      "type": "object",
      "properties": {
        "is_returned": { "type": "boolean" },
        "return_code": {
          "type": "string",
          "pattern": "^[A-Z]{1}\\d{2}$",
          "description": "NACHA return code (e.g., R01)"
        },
        "return_reason": { "type": "string" },
        "return_datetime": { "type": "string", "format": "date-time" }
      }
    }
  },
  "additionalProperties": true
}
```

---

## Implementation Roadmap

### Phase 1: Foundation (Sprint 1-2)
- [ ] Add schema versioning to unified schema
- [ ] Document current payment types in JSON Schema format
- [ ] Create reusable field groups (PartyDetails, TimelineDetails, FeeBreakdown)
- [ ] Set up schema registry and versioning system

### Phase 2: Enhancement (Sprint 3-4)
- [ ] Implement tokenization for all sensitive fields
- [ ] Restructure payment_details for each payment type
- [ ] Add compliance status tracking
- [ ] Enhance timeline fields (requested → submitted → settled)

### Phase 3: Event Architecture (Sprint 5-6)
- [ ] Design transaction event model
- [ ] Implement event sequence tracking
- [ ] Update CDC to emit events instead of row changes

### Phase 4: Standards Alignment (Sprint 7+)
- [ ] Map to ISO 20022 concepts where applicable
- [ ] Create ISO 20022 input/output transformers
- [ ] Document compliance mappings

---

## Example Transformations

### ACH from Source to Unified Schema

**Input (iPay format):**
```json
{
  "txn_id": "ipay_123",
  "sec_code": "PPD",
  "txn_type": "CR",
  "amount": 1500.00,
  "eff_date": "2026-02-15",
  "trace_num": "000111000001"
}
```

**Output (Unified Schema):**
```json
{
  "transaction_id": "txn_jh_20260215_001",
  "payment_type": "ACH",
  "payment_subtype": "ACH_CREDIT",
  "source_system": "ipay",
  "source_transaction_id": "ipay_123",
  "amount": 1500.00,
  "status": "INITIATED",
  "payment_details": {
    "payment_type": "ACH",
    "standard_entry_class_code": "PPD",
    "transaction_type": "CREDIT",
    "ach_trace_number": "000111000001"
  },
  "timeline": {
    "requested_datetime": "2026-02-15T14:30:00Z",
    "transaction_date": "2026-02-15"
  }
}
```

---

## Key Takeaways

1. **Versioning is critical** - Plan for schema evolution from day one
2. **Tokenization is non-negotiable** - Never store raw sensitive data in transaction records
3. **Composition beats inheritance** - Build from reusable field groups
4. **Multi-rail readiness** - Design as if you'll add 5 new rails tomorrow
5. **Standard compliance** - Leverage ISO 20022 concepts without full compliance burden
6. **Event-based thinking** - Transactions are sequences of state changes, not snapshots
7. **Standardization enables automation** - Rich, consistent data reduces manual intervention

---

## References

- [Payment Gateway Architecture Explained: Best Practices & Design Guide](https://www.unipaas.com/blog/payment-gateway-architecture)
- [Payments modernization 101: Key concepts to know](https://www.aciworldwide.com/payments-modernization)
- [How to build a Scalable Payments System (Reference Architecture)](https://www.cockroachlabs.com/blog/cockroachdb-payments-system-architecture/)
- [ISO 20022 and JSON, balancing standardisation and flexibility in APIs](https://www.mastercard.com/global/en/news-and-trends/Insights/2024/iso-20022-and-json-balancing-standardisation-and-flexibility-in--.html)
- [Best Payment APIs for Developers in 2026](https://blog.postman.com/best-payment-apis-for-developers/)
- [ISO 20022 Standards - SWIFT](https://www.swift.com/standards/iso-20022/iso-20022-standards)
- [JSON Schema: The Blueprint for Financial Data](https://www.lightspark.com/glossary/json-schema)
- [Recurring Payments Schema Design in DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/data-modeling-schema-recurring-payments.html)

