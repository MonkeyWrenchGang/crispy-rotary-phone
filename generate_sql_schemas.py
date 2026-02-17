#!/usr/bin/env python3
"""
Generate SQL DDL scripts from extracted schema definitions.
Creates CREATE TABLE statements for all layers (Raw, Silver, Gold, Reference, Metadata).
"""

import json
import os
from typing import Dict, List, Any

# SQL type adjustments for better compatibility
SQL_TYPE_OVERRIDES = {
    'VARCHAR(255)': 'VARCHAR(255)',
    'NUMERIC(18,2)': 'NUMERIC(18,2)',
    'NUMERIC': 'NUMERIC(18,2)',
    'TIMESTAMP': 'TIMESTAMP',
    'DATE': 'DATE',
    'BOOLEAN': 'BOOLEAN',
}

def sanitize_name(name: str) -> str:
    """Sanitize table/column names for SQL."""
    # Replace spaces and special chars with underscores, lowercase
    return name.lower().replace(' ', '_').replace('-', '_').replace('.', '_')

def generate_table_ddl(schema_name: str, fields: List[Dict], table_comment: str = "") -> str:
    """Generate CREATE TABLE DDL for a schema."""
    table_name = sanitize_name(schema_name)
    
    lines = [f"CREATE TABLE {table_name} ("]
    
    # Add columns
    column_defs = []
    primary_keys = []
    
    for field in fields:
        field_name = sanitize_name(field['field_name'])
        sql_type = field.get('data_type_sql', 'VARCHAR(255)')
        is_nullable = field.get('is_nullable', True)
        is_pk = field.get('is_primary_key', False)
        description = field.get('description', '')
        
        # Build column definition
        nullable_str = 'NULL' if is_nullable else 'NOT NULL'
        col_def = f"    {field_name} {sql_type} {nullable_str}"
        
        # Add comment if description exists
        if description:
            # Escape single quotes in description
            desc_escaped = description.replace("'", "''")
            col_def += f" COMMENT '{desc_escaped}'"
        
        column_defs.append(col_def)
        
        if is_pk:
            primary_keys.append(field_name)
    
    lines.append(',\n'.join(column_defs))
    
    # Add primary key constraint
    if primary_keys:
        pk_fields = ', '.join(primary_keys)
        lines.append(f",\n    PRIMARY KEY ({pk_fields})")
    
    lines.append(");")
    
    # Add table comment
    if table_comment:
        comment_escaped = table_comment.replace("'", "''")
        lines.append(f"\nCOMMENT ON TABLE {table_name} IS '{comment_escaped}';")
    
    return '\n'.join(lines)

def generate_raw_schemas(schemas: Dict[str, Any], output_dir: str):
    """Generate SQL DDL for all raw layer tables."""
    raw_tables = ['Raw_ACH', 'Raw_Wire', 'Raw_Card', 'Raw_Zelle', 
                  'Raw_RTP_FedNow', 'Raw_Check_RDC', 'Raw_BillPay']
    
    for table_name in raw_tables:
        if table_name not in schemas:
            continue
        
        schema = schemas[table_name]
        fields = schema.get('fields', [])
        
        if not fields:
            print(f"Warning: {table_name} has no fields, skipping")
            continue
        
        # Generate DDL
        payment_type = table_name.replace('Raw_', '').replace('_', ' ').title()
        table_comment = f"Raw {payment_type} transaction data from source systems"
        ddl = generate_table_ddl(table_name, fields, table_comment)
        
        # Write to file
        output_file = os.path.join(output_dir, f"{sanitize_name(table_name)}.sql")
        with open(output_file, 'w') as f:
            f.write(f"-- {table_name} Table Definition\n")
            f.write(f"-- Generated from JHBI Data Catalog\n\n")
            f.write(ddl)
            f.write("\n")
        
        print(f"Generated: {output_file} ({len(fields)} fields)")

def generate_silver_schema(schemas: Dict[str, Any], output_dir: str):
    """Generate SQL DDL for Unified_Silver table."""
    if 'Unified_Silver' not in schemas:
        print("Warning: Unified_Silver schema not found")
        return
    
    schema = schemas['Unified_Silver']
    fields = schema.get('fields', [])
    
    if not fields:
        print("Warning: Unified_Silver has no fields, skipping")
        return
    
    table_comment = "Unified payment transaction table combining all payment types (Silver layer)"
    ddl = generate_table_ddl('Unified_Silver', fields, table_comment)
    
    output_file = os.path.join(output_dir, "unified_silver.sql")
    with open(output_file, 'w') as f:
        f.write("-- Unified_Silver Table Definition\n")
        f.write("-- Unified view combining all payment types\n")
        f.write("-- Generated from JHBI Data Catalog\n\n")
        f.write(ddl)
        f.write("\n")
    
    print(f"Generated: {output_file} ({len(fields)} fields)")

def generate_gold_schemas(schemas: Dict[str, Any], output_dir: str):
    """Generate SQL DDL for Gold layer tables."""
    if 'Gold_ByPaymentType' not in schemas:
        print("Warning: Gold_ByPaymentType schema not found")
        return
    
    schema = schemas['Gold_ByPaymentType']
    fields = schema.get('fields', [])
    
    # If no fields extracted, create a basic structure based on common patterns
    if not fields:
        print("Note: Gold_ByPaymentType has no extracted fields, creating basic structure")
        # Create a basic aggregation table
        basic_fields = [
            {
                'field_name': 'payment_type',
                'data_type_sql': 'VARCHAR(50)',
                'is_nullable': False,
                'is_primary_key': False,
                'description': 'Payment type (ACH, Wire, Card, etc.)'
            },
            {
                'field_name': 'aggregation_date',
                'data_type_sql': 'DATE',
                'is_nullable': False,
                'is_primary_key': False,
                'description': 'Date of aggregation'
            },
            {
                'field_name': 'transaction_count',
                'data_type_sql': 'BIGINT',
                'is_nullable': False,
                'is_primary_key': False,
                'description': 'Total number of transactions'
            },
            {
                'field_name': 'total_amount',
                'data_type_sql': 'NUMERIC(18,2)',
                'is_nullable': True,
                'is_primary_key': False,
                'description': 'Total transaction amount'
            }
        ]
        fields = basic_fields
    
    table_comment = "Gold layer aggregated data by payment type"
    ddl = generate_table_ddl('Gold_ByPaymentType', fields, table_comment)
    
    output_file = os.path.join(output_dir, "gold_by_payment_type.sql")
    with open(output_file, 'w') as f:
        f.write("-- Gold_ByPaymentType Table Definition\n")
        f.write("-- Aggregated analytical data by payment type\n")
        f.write("-- Generated from JHBI Data Catalog\n\n")
        f.write(ddl)
        f.write("\n")
    
    print(f"Generated: {output_file} ({len(fields)} fields)")

def generate_reference_tables(output_dir: str):
    """Generate reference/lookup tables."""
    
    # Payment Types reference table
    payment_types_ddl = """CREATE TABLE ref_payment_types (
    payment_type_code VARCHAR(20) NOT NULL,
    payment_type_name VARCHAR(100) NOT NULL,
    description VARCHAR(500),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_timestamp TIMESTAMP,
    PRIMARY KEY (payment_type_code)
);

COMMENT ON TABLE ref_payment_types IS 'Reference table for payment types (ACH, Wire, Card, etc.)';
"""
    
    # Status Codes reference table
    status_codes_ddl = """CREATE TABLE ref_status_codes (
    status_code VARCHAR(20) NOT NULL,
    status_name VARCHAR(100) NOT NULL,
    status_category VARCHAR(50),
    description VARCHAR(500),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (status_code)
);

COMMENT ON TABLE ref_status_codes IS 'Reference table for transaction status codes';
"""
    
    # ACH Return Reason Codes
    ach_return_codes_ddl = """CREATE TABLE ref_ach_return_codes (
    return_code VARCHAR(10) NOT NULL,
    return_description VARCHAR(500) NOT NULL,
    category VARCHAR(50),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (return_code)
);

COMMENT ON TABLE ref_ach_return_codes IS 'NACHA ACH return reason codes (R01-R85)';
"""
    
    # Transaction Directions
    transaction_directions_ddl = """CREATE TABLE ref_transaction_directions (
    direction_code VARCHAR(10) NOT NULL,
    direction_name VARCHAR(50) NOT NULL,
    description VARCHAR(200),
    PRIMARY KEY (direction_code)
);

COMMENT ON TABLE ref_transaction_directions IS 'Transaction direction reference (INBOUND, OUTBOUND)';
"""
    
    tables = {
        'ref_payment_types.sql': payment_types_ddl,
        'ref_status_codes.sql': status_codes_ddl,
        'ref_ach_return_codes.sql': ach_return_codes_ddl,
        'ref_transaction_directions.sql': transaction_directions_ddl
    }
    
    for filename, ddl in tables.items():
        output_file = os.path.join(output_dir, filename)
        with open(output_file, 'w') as f:
            f.write(f"-- {filename.replace('.sql', '').replace('_', ' ').title()} Table Definition\n")
            f.write("-- Reference/Lookup Table\n\n")
            f.write(ddl)
            f.write("\n")
        print(f"Generated: {output_file}")

def generate_metadata_tables(schemas: Dict[str, Any], output_dir: str):
    """Generate metadata and catalog tables."""
    
    # Data Catalog table
    data_catalog_ddl = """CREATE TABLE metadata_data_catalog (
    catalog_id BIGSERIAL NOT NULL,
    table_name VARCHAR(255) NOT NULL,
    column_name VARCHAR(255) NOT NULL,
    data_type VARCHAR(50),
    nullable BOOLEAN,
    is_primary_key BOOLEAN DEFAULT FALSE,
    is_foreign_key BOOLEAN DEFAULT FALSE,
    is_pci BOOLEAN DEFAULT FALSE,
    is_pii BOOLEAN DEFAULT FALSE,
    description VARCHAR(1000),
    cdc_source_field VARCHAR(255),
    notes VARCHAR(1000),
    created_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_timestamp TIMESTAMP,
    PRIMARY KEY (catalog_id),
    UNIQUE (table_name, column_name)
);

CREATE INDEX idx_data_catalog_table ON metadata_data_catalog(table_name);
CREATE INDEX idx_data_catalog_pci_pii ON metadata_data_catalog(is_pci, is_pii) WHERE is_pci = TRUE OR is_pii = TRUE;

COMMENT ON TABLE metadata_data_catalog IS 'Metadata catalog for all tables and columns in the JHBI data platform';
"""
    
    # Source to Target mapping table
    source_target_ddl = """CREATE TABLE metadata_source_to_target (
    mapping_id BIGSERIAL NOT NULL,
    source_system VARCHAR(100) NOT NULL,
    source_table VARCHAR(255) NOT NULL,
    source_field VARCHAR(255) NOT NULL,
    target_table VARCHAR(255) NOT NULL,
    target_field VARCHAR(255) NOT NULL,
    transformation_rule VARCHAR(500),
    data_type VARCHAR(50),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_timestamp TIMESTAMP,
    PRIMARY KEY (mapping_id)
);

CREATE INDEX idx_source_target_source ON metadata_source_to_target(source_system, source_table);
CREATE INDEX idx_source_target_target ON metadata_source_to_target(target_table);

COMMENT ON TABLE metadata_source_to_target IS 'Mapping between source systems and target tables/fields';
"""
    
    # BigQuery Dataset Layout (simplified)
    bq_layout_ddl = """CREATE TABLE metadata_bq_dataset_layout (
    layout_id BIGSERIAL NOT NULL,
    dataset_name VARCHAR(255) NOT NULL,
    table_name VARCHAR(255) NOT NULL,
    layer VARCHAR(50) NOT NULL,
    description VARCHAR(1000),
    created_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (layout_id),
    UNIQUE (dataset_name, table_name)
);

COMMENT ON TABLE metadata_bq_dataset_layout IS 'BigQuery dataset and table layout metadata';
"""
    
    tables = {
        'metadata_data_catalog.sql': data_catalog_ddl,
        'metadata_source_to_target.sql': source_target_ddl,
        'metadata_bq_dataset_layout.sql': bq_layout_ddl
    }
    
    for filename, ddl in tables.items():
        output_file = os.path.join(output_dir, filename)
        with open(output_file, 'w') as f:
            f.write(f"-- {filename.replace('.sql', '').replace('_', ' ').title()} Table Definition\n")
            f.write("-- Metadata Table\n\n")
            f.write(ddl)
            f.write("\n")
        print(f"Generated: {output_file}")

def main():
    # Load schemas
    with open('schemas.json', 'r') as f:
        schemas = json.load(f)
    
    # Create output directories
    os.makedirs('schemas/raw', exist_ok=True)
    os.makedirs('schemas/silver', exist_ok=True)
    os.makedirs('schemas/gold', exist_ok=True)
    os.makedirs('schemas/reference', exist_ok=True)
    os.makedirs('schemas/metadata', exist_ok=True)
    
    print("Generating SQL DDL scripts...\n")
    
    # Generate raw layer schemas
    print("=== Raw Layer ===")
    generate_raw_schemas(schemas, 'schemas/raw')
    
    # Generate silver layer schema
    print("\n=== Silver Layer ===")
    generate_silver_schema(schemas, 'schemas/silver')
    
    # Generate gold layer schemas
    print("\n=== Gold Layer ===")
    generate_gold_schemas(schemas, 'schemas/gold')
    
    # Generate reference tables
    print("\n=== Reference Tables ===")
    generate_reference_tables('schemas/reference')
    
    # Generate metadata tables
    print("\n=== Metadata Tables ===")
    generate_metadata_tables(schemas, 'schemas/metadata')
    
    print("\nSQL schema generation complete!")

if __name__ == '__main__':
    main()

