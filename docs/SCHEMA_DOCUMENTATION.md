# JHBI Payment Products Schema Documentation

## Table of Contents
1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Schema Layers](#schema-layers)
4. [Data Dictionary](#data-dictionary)
5. [Implementation Guide](#implementation-guide)
6. [CDC Setup](#cdc-setup)
7. [Multi-Tenancy](#multi-tenancy)
8. [Security and Compliance](#security-and-compliance)

## Overview

The JHBI Payment Products schema supports a data-as-a-service platform for Jack Henry payment products. The system captures transaction data from multiple source systems (iPay, EPS, Payrailz, BPS) and provides a unified view across payment types.

### Payment Types Supported
- **ACH** - Automated Clearing House transactions
- **Wire** - Wire transfers
- **Card** - Card transactions (credit/debit)
- **Zelle** - Zelle P2P payments
- **RTP/FedNow** - Real-time payments (RTP and FedNow networks)
- **Check/RDC** - Check and Remote Deposit Capture
- **BillPay** - Bill payment transactions

## Architecture

The schema follows a **multi-layered data architecture**:

```
Source Systems → Raw Layer → Silver Layer → Gold Layer
     (CDC)      (Source)    (Unified)      (Analytics)
```

### Layer Descriptions

1. **Raw Layer**: Source-specific tables maintaining original structure from each payment system
2. **Silver Layer**: Unified view combining all payment types into a single normalized structure
3. **Gold Layer**: Aggregated analytical tables for reporting and analytics
4. **Reference Layer**: Lookup tables for codes, types, and statuses
5. **Metadata Layer**: Data catalog and mapping tables

## Schema Layers

### Raw Layer Tables

#### raw_ach
ACH transaction data from source systems.

**Key Fields:**
- `ach_transaction_id` (PK) - Unique transaction identifier
- `trace_number` - ACH trace number (15 digits, NACHA standard)
- `transaction_code` - Standard Entry Class code (PPD, CCD, WEB, TEL, etc.)
- `amount` - Transaction amount
- `effective_entry_date` - Intended settlement date
- `settlement_date` - Actual settlement date
- `direction` - INBOUND or OUTBOUND
- `status` - PENDING, SETTLED, RETURNED, NOC

**CDC Fields:**
- `_cdc_sequence_id`, `_cdc_operation`, `_cdc_timestamp`, `_cdc_source_system`, `_cdc_load_timestamp`

**Security:**
- `originator_account_number` - PCI (tokenized)
- `receiver_account_number` - PCI (tokenized)
- `originator_name` - PII
- `receiver_name` - PII

#### raw_wire
Wire transfer transaction data.

**Key Fields:**
- `wire_transaction_id` (PK)
- `wire_reference_number` - Wire reference number
- `amount` - Transaction amount
- `value_date` - Value date
- `direction` - INBOUND or OUTBOUND
- `status` - PENDING, SETTLED, CANCELLED, REJECTED

#### raw_card
Card transaction data.

**Key Fields:**
- `card_transaction_id` (PK)
- `card_number` - PCI (tokenized)
- `transaction_type` - AUTHORIZATION, CAPTURE, REFUND, VOID, SETTLEMENT
- `amount` - Transaction amount
- `transaction_date` - Transaction date
- `settlement_date` - Settlement date
- `status` - PENDING, APPROVED, DECLINED, SETTLED, REFUNDED, VOIDED

#### raw_zelle
Zelle P2P payment data.

**Key Fields:**
- `zelle_transaction_id` (PK)
- `amount` - Transaction amount
- `transaction_date` - Transaction date
- `direction` - INBOUND or OUTBOUND
- `status` - PENDING, COMPLETED, FAILED, CANCELLED

#### raw_rtp_fednow
Real-time payment data (RTP and FedNow networks).

**Key Fields:**
- `instant_payment_id` (PK)
- `network_type` - RTP or FedNow
- `amount` - Transaction amount
- `transaction_date` - Transaction date
- `direction` - INBOUND or OUTBOUND
- `status` - PENDING, COMPLETED, FAILED, CANCELLED

#### raw_check_rdc
Check and Remote Deposit Capture data.

**Key Fields:**
- `check_transaction_id` (PK)
- `amount` - Transaction amount
- `deposit_date` - Deposit date
- `status` - PENDING, APPROVED, REJECTED, SETTLED

#### raw_billpay
Bill payment transaction data.

**Key Fields:**
- `bill_pay_transaction_id` (PK)
- `amount` - Payment amount
- `payment_date` - Payment date
- `status` - PENDING, SCHEDULED, PROCESSED, CANCELLED, FAILED

### Silver Layer

#### unified_silver
Unified view combining all payment types.

**Key Fields:**
- `unified_payment_id` (PK) - Unified payment identifier
- `source_transaction_id` - Original transaction ID from source
- `source_system` - Source system identifier
- `payment_type` - ACH, WIRE, CARD, ZELLE, RTP, FEDNOW, CHECK, RDC, BILLPAY
- `amount` - Transaction amount
- `transaction_date` - Transaction date
- `status` - Transaction status
- `_tenant_id` - Multi-tenant identifier

### Gold Layer

#### gold_by_payment_type
Aggregated analytics by payment type.

**Key Fields:**
- `payment_type` (PK) - Payment type
- `aggregation_date` (PK) - Date of aggregation
- `transaction_count` - Total number of transactions
- `total_amount` - Total transaction amount

### Reference Tables

#### ref_payment_types
Payment type lookup table.

#### ref_status_codes
Transaction status code lookup.

#### ref_ach_return_codes
NACHA ACH return reason codes (R01-R85).

#### ref_transaction_directions
Transaction direction lookup (INBOUND, OUTBOUND).

### Metadata Tables

#### metadata_data_catalog
Data catalog containing metadata for all tables and columns.

#### metadata_source_to_target
Mapping between source systems and target tables/fields.

#### metadata_bq_dataset_layout
BigQuery dataset and table layout metadata.

## Data Dictionary

See `schemas.json` for complete field-level documentation including:
- Field names
- Data types (BigQuery and SQL)
- Nullability
- Primary/Foreign key indicators
- PCI/PII flags
- Descriptions
- CDC source field mappings
- Notes

## Implementation Guide

### Prerequisites
- PostgreSQL 12+ (or compatible database)
- Python 3.9+ (for schema generation scripts)

### Deployment Steps

1. **Extract Schemas**
   ```bash
   python3 extract_schemas.py
   ```
   This generates `schemas.json` from the Excel catalog.

2. **Generate SQL DDL**
   ```bash
   python3 generate_sql_schemas.py
   ```
   This creates all SQL DDL files in the `schemas/` directory.

3. **Create Tables**
   ```bash
   # Create raw layer
   psql -d jhbi_db -f schemas/raw/raw_ach.sql
   psql -d jhbi_db -f schemas/raw/raw_wire.sql
   # ... repeat for all raw tables
   
   # Create silver layer
   psql -d jhbi_db -f schemas/silver/unified_silver.sql
   
   # Create gold layer
   psql -d jhbi_db -f schemas/gold/gold_by_payment_type.sql
   
   # Create reference tables
   psql -d jhbi_db -f schemas/reference/ref_payment_types.sql
   # ... repeat for all reference tables
   
   # Create metadata tables
   psql -d jhbi_db -f schemas/metadata/metadata_data_catalog.sql
   # ... repeat for all metadata tables
   ```

4. **Add Constraints and Indexes**
   ```bash
   psql -d jhbi_db -f add_constraints_indexes.sql
   ```

### Database Configuration

#### Recommended Settings (PostgreSQL)
```sql
-- Enable row-level security
ALTER TABLE raw_ach ENABLE ROW LEVEL SECURITY;
-- ... repeat for all transaction tables

-- Create policies for multi-tenancy
CREATE POLICY tenant_isolation ON raw_ach
    FOR ALL
    USING (_tenant_id = current_setting('app.tenant_id')::VARCHAR);
```

## CDC Setup

### Change Data Capture Pattern

All transaction tables include CDC metadata columns:

- `_cdc_sequence_id` - Monotonically increasing sequence for ordering
- `_cdc_operation` - Operation type: I (Insert), U (Update), D (Delete)
- `_cdc_timestamp` - Timestamp when change was captured at source
- `_cdc_source_system` - Source application identifier (e.g., ipay, eps, cps)
- `_cdc_load_timestamp` - Timestamp when record landed in database

### CDC Implementation

1. **Source System Configuration**
   - Enable CDC on source databases
   - Configure CDC to capture all DML operations
   - Set up CDC sequence generation

2. **ETL Pipeline**
   - Read CDC changes from source
   - Apply tokenization for PCI fields
   - Load into raw layer tables
   - Transform to silver layer

3. **Incremental Loading**
   ```sql
   -- Example: Load only new/updated records
   SELECT * FROM raw_ach
   WHERE _cdc_load_timestamp > :last_load_timestamp
   ORDER BY _cdc_sequence_id;
   ```

## Multi-Tenancy

### Tenant Isolation

All transaction tables include `_tenant_id` for row-level security:

```sql
-- Example: Query only tenant's data
SELECT * FROM raw_ach
WHERE _tenant_id = 'tenant_123';
```

### Row-Level Security (PostgreSQL)

```sql
-- Enable RLS
ALTER TABLE raw_ach ENABLE ROW LEVEL SECURITY;

-- Create policy
CREATE POLICY tenant_isolation_policy ON raw_ach
    FOR ALL
    USING (_tenant_id = current_setting('app.current_tenant_id', true));
```

## Security and Compliance

### PCI Data Handling

Fields marked as PCI (Payment Card Industry) must be:
- **Tokenized** at the CDC layer
- **Encrypted** at rest
- **Masked** in logs and non-production environments

**PCI Fields:**
- Account numbers (originator/receiver)
- Card numbers
- Other payment instrument identifiers

### PII Data Handling

Fields marked as PII (Personally Identifiable Information) must be:
- **Encrypted** at rest
- **Access controlled** based on business need
- **Masked** in non-production environments

**PII Fields:**
- Names (originator/receiver)
- Addresses
- Other personal identifiers

### Data Classification

All fields are classified in the schema:
- **PCI** - Payment Card Industry data
- **PII** - Personally Identifiable Information
- **Standard** - Non-sensitive data

### Access Control

1. **Database Level**
   - Row-level security using `_tenant_id`
   - Role-based access control

2. **Application Level**
   - API authentication
   - Field-level masking based on user permissions

3. **Audit Trail**
   - All CDC operations are logged
   - `_cdc_timestamp` provides audit trail

## Performance Considerations

### Indexing Strategy

Indexes are created on:
- Primary keys (automatic)
- Foreign keys
- Frequently queried columns (`_tenant_id`, `_cdc_timestamp`, `status`, `transaction_date`)
- Join columns

### Partitioning

For large tables, consider partitioning by:
- Date (`_cdc_timestamp`, `transaction_date`)
- Tenant (`_tenant_id`)

### Query Optimization

1. Always filter by `_tenant_id` for multi-tenant queries
2. Use date ranges for time-based queries
3. Leverage indexes on status and payment_type fields

## Maintenance

### Schema Updates

1. Update `JHBI_Data_Catalog.xlsx`
2. Re-run `extract_schemas.py`
3. Review changes in `schemas.json`
4. Generate new DDL with `generate_sql_schemas.py`
5. Create migration scripts
6. Test in development
7. Deploy to production

### Data Retention

Consider implementing:
- Archive old data to cold storage
- Partition by date for easier purging
- Retention policies based on regulatory requirements

## References

- [JHBI Data Catalog Excel](JHBI_Data_Catalog.xlsx)
- [Payment Products Research](JH_Payment_Products_Research.docx)
- [Schema Definitions (JSON)](schemas.json)
- [ERD Diagram](ERD.md)


