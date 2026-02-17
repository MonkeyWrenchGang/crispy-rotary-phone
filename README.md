# JHBI Payment Products Database Schema

This repository contains the database schema definitions for the JHBI (Jack Henry Business Intelligence) Payment Products data-as-a-service platform.

## Overview

The schema supports multiple payment types from Jack Henry source systems:
- ACH (Automated Clearing House)
- Wire Transfers
- Card Transactions
- Zelle P2P Payments
- RTP/FedNow Real-time Payments
- Check/Remote Deposit Capture
- Bill Payment

## Project Structure

```
.
├── JHBI_Data_Catalog.xlsx          # Source Excel file with schema definitions
├── JH_Payment_Products_Research.docx # Business context document
├── extract_schemas.py               # Script to extract schemas from Excel
├── generate_sql_schemas.py          # Script to generate SQL DDL files
├── scripts/
│   └── validate_rail_details.py     # Validates rail_details_json against rail schema contracts
├── add_constraints_indexes.sql      # Constraints and indexes
├── schemas.json                     # Extracted schema definitions (JSON)
├── payment_products_research.txt    # Extracted text from Word doc
│
├── schemas/                         # SQL DDL files
│   ├── raw/                         # Raw layer tables (source-specific)
│   │   ├── raw_ach.sql
│   │   ├── raw_wire.sql
│   │   ├── raw_card.sql
│   │   ├── raw_zelle.sql
│   │   ├── raw_rtp_fednow.sql
│   │   ├── raw_check_rdc.sql
│   │   └── raw_billpay.sql
│   ├── silver/                      # Silver layer (unified)
│   │   ├── unified_silver.sql
│   │   ├── unified_transactions_bigquery.sql
│   │   ├── unified_transactions_postgresql.sql
│   │   ├── cdc_merge_bigquery.sql
│   │   └── cdc_merge_postgresql.sql
│   ├── unified_payment_transactions.sql  # Unified table with JSON for payment details
│   └── unified_payment_transactions_constraints.sql  # JSON indexes and validations
│   ├── gold/                        # Gold layer (analytics)
│   │   └── gold_by_payment_type.sql
│   ├── reference/                   # Reference/lookup tables
│   │   ├── ref_payment_types.sql
│   │   ├── ref_status_codes.sql
│   │   ├── ref_ach_return_codes.sql
│   │   └── ref_transaction_directions.sql
│   ├── rail_json_schemas/
│   │   └── v1/
│   │       ├── ach_v1.schema.json
│   │       ├── wire_v1.schema.json
│   │       └── card_v1.schema.json
│   └── metadata/                    # Metadata tables
│       ├── metadata_data_catalog.sql
│       ├── metadata_source_to_target.sql
│       └── metadata_bq_dataset_layout.sql
│
└── docs/                            # Documentation
    ├── ERD.md                       # Entity Relationship Diagram
    ├── SCHEMA_DOCUMENTATION.md      # Complete schema documentation
    └── payment_details_json_examples.md  # JSON structure examples for each payment type
```

## Quick Start

### 1. Extract Schemas from Excel

```bash
python3 extract_schemas.py
```

This reads `JHBI_Data_Catalog.xlsx` and generates `schemas.json`.

### 2. Generate SQL DDL Files

```bash
python3 generate_sql_schemas.py
```

This creates all SQL DDL files in the `schemas/` directory structure.

### 3. Deploy to Database

```bash
# Example for PostgreSQL
psql -d jhbi_database -f schemas/raw/raw_ach.sql
psql -d jhbi_database -f schemas/raw/raw_wire.sql
# ... continue for all tables

# Add constraints and indexes
psql -d jhbi_database -f add_constraints_indexes.sql
```

### 4. Validate Rail JSON Payloads Before Load

```bash
python3 scripts/validate_rail_details.py \
  --input-file sample_transactions.ndjson \
  --schema-version v1
```

Use `--strict` to fail on unknown payment rails.

## Schema Architecture

The schema follows a multi-layered architecture:

```
Source Systems (iPay, EPS, Payrailz, BPS)
    ↓ [CDC]
Raw Layer (Source-specific tables)
    ↓ [Transformation]
Silver Layer (Unified view)
    ↓ [Aggregation]
Gold Layer (Analytics)
```

### Unified Payment Transactions Table

**Recommended approach**: Use `unified_payment_transactions.sql` which provides a single table for all payment types with:
- Common fields (amount, date, status, parties, etc.) as columns
- Payment-type-specific fields stored in a `payment_details` JSONB column
- Efficient querying with JSON indexes
- Type-specific validation constraints

This approach simplifies queries across payment types while preserving type-specific attributes. See `docs/payment_details_json_examples.md` for JSON structure examples.

### Layer Descriptions

- **Raw Layer**: Maintains original structure from source systems, one table per payment type
- **Silver Layer**: Unified normalized view combining all payment types
- **Gold Layer**: Aggregated analytical tables for reporting
- **Reference Layer**: Lookup tables for codes and types
- **Metadata Layer**: Data catalog and mapping information

## Key Features

### Change Data Capture (CDC)
All transaction tables include CDC metadata:
- `_cdc_sequence_id` - Ordering sequence
- `_cdc_operation` - Operation type (I/U/D)
- `_cdc_timestamp` - Source timestamp
- `_cdc_source_system` - Source identifier
- `_cdc_load_timestamp` - Load timestamp

### Multi-Tenancy
All tables include `_tenant_id` for row-level security and tenant isolation.

### Security & Compliance
- **PCI Fields**: Account numbers are tokenized (marked in schema)
- **PII Fields**: Personal information is flagged for encryption
- **Data Classification**: All fields are classified in the schema

## Documentation

- **[Schema Documentation](docs/SCHEMA_DOCUMENTATION.md)** - Complete schema reference
- **[ERD Diagram](docs/ERD.md)** - Entity relationship diagram
- **[schemas.json](schemas.json)** - Machine-readable schema definitions

## Tables Summary

| Layer | Table Count | Description |
|-------|------------|-------------|
| Raw | 7 | Source-specific transaction tables |
| Silver | 1 | Unified payment transaction table |
| Gold | 1 | Aggregated analytics table |
| Reference | 4 | Lookup/reference tables |
| Metadata | 3 | Data catalog and mapping tables |
| **Total** | **16** | |

## Requirements

- Python 3.9+
- PostgreSQL 12+ (or compatible database)
- Access to `JHBI_Data_Catalog.xlsx` for schema extraction

## Notes

- The schema is designed to be database-agnostic but uses PostgreSQL syntax by default
- All VARCHAR fields default to 255 characters (adjust as needed)
- Foreign key constraints are optional and commented out in `add_constraints_indexes.sql`
- Partitioning hints are provided for large-scale deployments

## License

Internal use only - Jack Henry & Associates

