# Entity Relationship Diagram - JHBI Payment Products Schema

## Overview
This document describes the entity relationships for the JHBI payment products data catalog system. The schema follows a multi-layered architecture: Raw → Silver → Gold.

## Architecture Layers

### Raw Layer
Contains source-specific transaction tables for each payment type:
- `raw_ach` - ACH transactions
- `raw_wire` - Wire transfers
- `raw_card` - Card transactions
- `raw_zelle` - Zelle payments
- `raw_rtp_fednow` - Real-time payments (RTP/FedNow)
- `raw_check_rdc` - Check/Remote Deposit Capture
- `raw_billpay` - Bill payment transactions

### Silver Layer
- `unified_silver` - Unified view combining all payment types

### Gold Layer
- `gold_by_payment_type` - Aggregated analytical data by payment type

### Reference Tables
- `ref_payment_types` - Payment type lookup
- `ref_status_codes` - Transaction status codes
- `ref_ach_return_codes` - ACH return reason codes
- `ref_transaction_directions` - Transaction direction (INBOUND/OUTBOUND)

### Metadata Tables
- `metadata_data_catalog` - Data catalog metadata
- `metadata_source_to_target` - Source to target field mappings
- `metadata_bq_dataset_layout` - BigQuery dataset layout

## Entity Relationship Diagram

```mermaid
erDiagram
    %% Raw Layer Tables
    raw_ach ||--o{ unified_silver : "aggregates"
    raw_wire ||--o{ unified_silver : "aggregates"
    raw_card ||--o{ unified_silver : "aggregates"
    raw_zelle ||--o{ unified_silver : "aggregates"
    raw_rtp_fednow ||--o{ unified_silver : "aggregates"
    raw_check_rdc ||--o{ unified_silver : "aggregates"
    raw_billpay ||--o{ unified_silver : "aggregates"
    
    %% Silver to Gold
    unified_silver ||--o{ gold_by_payment_type : "aggregates"
    
    %% Reference Tables (optional relationships)
    ref_payment_types ||--o{ unified_silver : "references"
    ref_status_codes ||--o{ raw_ach : "references"
    ref_status_codes ||--o{ raw_wire : "references"
    ref_status_codes ||--o{ raw_card : "references"
    ref_ach_return_codes ||--o{ raw_ach : "references"
    ref_transaction_directions ||--o{ raw_ach : "references"
    
    %% Metadata
    metadata_data_catalog ||--o{ raw_ach : "describes"
    metadata_data_catalog ||--o{ raw_wire : "describes"
    metadata_data_catalog ||--o{ unified_silver : "describes"
    metadata_source_to_target ||--o{ unified_silver : "maps"
    
    %% Raw ACH Entity
    raw_ach {
        VARCHAR ach_transaction_id PK
        VARCHAR trace_number
        VARCHAR batch_number
        VARCHAR transaction_code
        VARCHAR transaction_type
        NUMERIC amount
        DATE effective_entry_date
        DATE settlement_date
        BOOLEAN same_day_flag
        VARCHAR direction
        VARCHAR status
        VARCHAR source_product
        VARCHAR _tenant_id
        TIMESTAMP _cdc_timestamp
        TIMESTAMP _cdc_load_timestamp
    }
    
    %% Unified Silver Entity
    unified_silver {
        VARCHAR unified_payment_id PK
        VARCHAR source_transaction_id
        VARCHAR source_system
        VARCHAR payment_type
        NUMERIC amount
        DATE transaction_date
        VARCHAR status
        VARCHAR _tenant_id
        TIMESTAMP _cdc_timestamp
    }
    
    %% Gold Layer Entity
    gold_by_payment_type {
        VARCHAR payment_type PK
        DATE aggregation_date PK
        BIGINT transaction_count
        NUMERIC total_amount
    }
    
    %% Reference Tables
    ref_payment_types {
        VARCHAR payment_type_code PK
        VARCHAR payment_type_name
        VARCHAR description
        BOOLEAN is_active
    }
    
    ref_status_codes {
        VARCHAR status_code PK
        VARCHAR status_name
        VARCHAR status_category
        VARCHAR description
    }
    
    ref_ach_return_codes {
        VARCHAR return_code PK
        VARCHAR return_description
        VARCHAR category
    }
```

## Key Relationships

### Data Flow
1. **Source Systems** → **Raw Layer**: Transaction data flows from source systems (iPay, EPS, Payrailz, BPS) into raw layer tables via CDC
2. **Raw Layer** → **Silver Layer**: Raw transactions are transformed and unified into the `unified_silver` table
3. **Silver Layer** → **Gold Layer**: Aggregated analytics are created in the gold layer

### Common Patterns

#### CDC Metadata
All raw and silver layer tables include CDC metadata columns:
- `_cdc_sequence_id` - Sequence for ordering changes
- `_cdc_operation` - Operation type (I/U/D)
- `_cdc_timestamp` - Source system timestamp
- `_cdc_source_system` - Source application identifier
- `_cdc_load_timestamp` - BigQuery ingestion time

#### Multi-Tenancy
All transaction tables include:
- `_tenant_id` - Financial institution identifier for row-level security

#### Common Transaction Fields
Most raw tables share common fields:
- Transaction ID (primary key)
- Amount
- Transaction date/settlement date
- Status
- Direction (INBOUND/OUTBOUND)
- Source product
- CDC metadata

## Table Counts

- **Raw Layer**: 7 tables (one per payment type)
- **Silver Layer**: 1 table (unified view)
- **Gold Layer**: 1 table (aggregations)
- **Reference Tables**: 4 tables
- **Metadata Tables**: 3 tables

**Total**: 16 tables


