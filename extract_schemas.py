#!/usr/bin/env python3
"""
Extract schema definitions from JHBI_Data_Catalog.xlsx
Reads all worksheets and extracts field definitions into structured format.
"""

import zipfile
import xml.etree.ElementTree as ET
import json
from typing import Dict, List, Any
from collections import OrderedDict

# BigQuery to SQL type mapping
BQ_TO_SQL_TYPE = {
    'STRING': 'VARCHAR',
    'NUMERIC(18,2)': 'NUMERIC(18,2)',
    'NUMERIC': 'NUMERIC',
    'DATE': 'DATE',
    'TIMESTAMP': 'TIMESTAMP',
    'BOOLEAN': 'BOOLEAN',
    'INTEGER': 'INTEGER',
    'INT64': 'BIGINT',
    'FLOAT64': 'DOUBLE PRECISION'
}

def get_cell_value(cell, shared_strings: List[str], ns: Dict) -> str:
    """Extract value from a cell, handling inline strings and shared strings."""
    # Check for inline string
    is_elem = cell.find('main:is', ns)
    if is_elem is not None:
        t_elem = is_elem.find('main:t', ns)
        if t_elem is not None:
            return t_elem.text or ''
    
    # Check for value
    v = cell.find('main:v', ns)
    if v is not None and v.text:
        val = v.text
        t = cell.get('t')
        if t == 's' and shared_strings:  # Shared string reference
            try:
                return shared_strings[int(val)]
            except (ValueError, IndexError):
                return val
        return val
    return ''

def extract_sheet_schema(zip_file: zipfile.ZipFile, sheet_name: str, sheet_file: str, 
                         shared_strings: List[str]) -> Dict[str, Any]:
    """Extract schema definition from a single worksheet."""
    ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    
    try:
        sheet_data = zip_file.read(sheet_file)
        sheet_root = ET.fromstring(sheet_data)
        rows = sheet_root.findall('.//main:row', ns)
    except Exception as e:
        print(f"Error reading {sheet_name}: {e}")
        return {'sheet_name': sheet_name, 'fields': [], 'error': str(e)}
    
    fields = []
    header_row = None
    header_indices = {}
    
    # Find header row
    for i, row in enumerate(rows):
        cells = row.findall('main:c', ns)
        if not cells:
            continue
        row_data = []
        for cell in cells:
            val = get_cell_value(cell, shared_strings, ns)
            row_data.append(val)
        
        # Check if this is the header row - look for "Field Name" as first column
        if row_data and len(row_data) > 0:
            first_val = str(row_data[0]) if row_data[0] else ''
            if first_val and 'Field Name' in first_val:
                header_row = i
                # Map header names to column indices
                for idx, val in enumerate(row_data):
                    if val and val.strip():
                        header_indices[val.strip()] = idx
                break
    
    if header_row is None:
        return {'sheet_name': sheet_name, 'fields': [], 'note': 'No header row found'}
    
    # Extract field definitions
    for i, row in enumerate(rows[header_row + 1:], start=header_row + 2):
        cells = row.findall('main:c', ns)
        if not cells:
            continue
        
        # Get all cell values
        row_data = []
        for cell in cells:
            row_data.append(get_cell_value(cell, shared_strings, ns))
        
        # Skip empty rows and section headers
        if not any(row_data) or not row_data[0]:
            continue
        
        field_name = row_data[0].strip()
        
        # Skip section header rows (merged cells)
        if field_name in ['Transaction Fields', 'CDC / Platform Metadata', 'Core Payment Fields', 
                          'Party Information', 'Amount and Date Fields', 'Status and Lifecycle Fields']:
            continue
        
        # Extract field definition
        field_def = {
            'field_name': field_name,
            'data_type_bq': row_data[header_indices.get('Data Type (BQ)', 1)].strip() if len(row_data) > 1 else '',
            'nullable': row_data[header_indices.get('Nullable', 2)].strip() if len(row_data) > 2 else '',
            'pk_fk': row_data[header_indices.get('PK/FK', 3)].strip() if len(row_data) > 3 else '',
            'pci_pii': row_data[header_indices.get('PCI/PII', 4)].strip() if len(row_data) > 4 else '',
            'description': row_data[header_indices.get('Description', 5)].strip() if len(row_data) > 5 else '',
            'cdc_source_field': row_data[header_indices.get('CDC Source Field (Example)', 6)].strip() if len(row_data) > 6 else '',
            'notes': row_data[header_indices.get('Notes', 7)].strip() if len(row_data) > 7 else '',
            'row_number': i
        }
        
        # Map BigQuery type to SQL type
        bq_type = field_def['data_type_bq']
        sql_type = BQ_TO_SQL_TYPE.get(bq_type, 'VARCHAR')
        if 'NUMERIC' in bq_type:
            # Extract precision and scale if specified
            if '(' in bq_type:
                sql_type = bq_type.replace('NUMERIC', 'NUMERIC')
            else:
                sql_type = 'NUMERIC'
        elif 'STRING' in bq_type:
            sql_type = 'VARCHAR(255)'  # Default length, can be adjusted
        elif bq_type == '':
            sql_type = 'VARCHAR(255)'
        
        field_def['data_type_sql'] = sql_type
        field_def['is_primary_key'] = 'PK' in field_def['pk_fk'].upper()
        field_def['is_foreign_key'] = 'FK' in field_def['pk_fk'].upper()
        field_def['is_pci'] = 'PCI' in field_def['pci_pii'].upper()
        field_def['is_pii'] = 'PII' in field_def['pci_pii'].upper()
        field_def['is_nullable'] = field_def['nullable'].upper() != 'N'
        
        fields.append(field_def)
    
    return {
        'sheet_name': sheet_name,
        'fields': fields,
        'field_count': len(fields)
    }

def extract_all_schemas(excel_file: str) -> Dict[str, Any]:
    """Extract all schema definitions from the Excel file."""
    import sys
    schemas = {}
    
    with zipfile.ZipFile(excel_file, 'r') as z:
        # Read shared strings
        try:
            shared_strings_data = z.read('xl/sharedStrings.xml')
            shared_strings_root = ET.fromstring(shared_strings_data)
            ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            shared_strings = [si.find('main:t', ns).text if si.find('main:t', ns) is not None else '' 
                            for si in shared_strings_root.findall('.//main:si', ns)]
        except:
            shared_strings = []
        
        # Read workbook to get sheet names
        workbook_data = z.read('xl/workbook.xml')
        workbook_root = ET.fromstring(workbook_data)
        ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
              'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
        
        sheet_mapping = {}
        sheets = workbook_root.findall('.//main:sheet', ns)
        for idx, sheet in enumerate(sheets, 1):
            sheet_name = sheet.get('name')
            # Try to get r:id attribute with namespace
            sheet_id = sheet.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            if not sheet_id:
                # Fallback: use index-based ID
                sheet_id = f'rId{idx}'
            sheet_mapping[sheet_id] = sheet_name
        
        # Read relationships to map sheet IDs to file names
        try:
            rels_data = z.read('xl/_rels/workbook.xml.rels')
            rels_root = ET.fromstring(rels_data)
            ns_rels = {'r': 'http://schemas.openxmlformats.org/package/2006/relationships'}
            relationships = {}
            for rel in rels_root.findall('.//r:Relationship', ns_rels):
                rel_id = rel.get('Id')
                target = rel.get('Target')
                if rel_id and target:
                    relationships[rel_id] = target
        except Exception as e:
            print(f"Warning: Could not read relationships: {e}", file=sys.stderr)
            relationships = {}
        
        # Extract each sheet
        for rel_id, sheet_name in sheet_mapping.items():
            if not rel_id or not sheet_name:
                continue
            if rel_id in relationships:
                sheet_file = relationships[rel_id]
                if sheet_file.startswith('/'):
                    sheet_file = sheet_file[1:]
                elif not sheet_file.startswith('xl/'):
                    sheet_file = f'xl/{sheet_file}'
            else:
                # Fallback: try to guess sheet file name from rId
                try:
                    sheet_num = rel_id.replace('rId', '')
                    sheet_file = f'xl/worksheets/sheet{sheet_num}.xml'
                except:
                    continue
            
            # Verify file exists before processing
            try:
                z.getinfo(sheet_file)
            except KeyError:
                print(f"Warning: Sheet file {sheet_file} not found for {sheet_name}", file=sys.stderr)
                continue
            
            print(f"Extracting {sheet_name} from {sheet_file}...", file=sys.stderr)
            schema = extract_sheet_schema(z, sheet_name, sheet_file, shared_strings)
            schemas[sheet_name] = schema
    
    return schemas

def main():
    import sys
    excel_file = 'JHBI_Data_Catalog.xlsx'
    print(f"Extracting schemas from {excel_file}...", file=sys.stderr)
    
    all_schemas = extract_all_schemas(excel_file)
    
    # Output to stdout as JSON
    json.dump(all_schemas, sys.stdout, indent=2, default=str)
    
    print(f"\nExtraction complete!", file=sys.stderr)
    print(f"Total sheets processed: {len(all_schemas)}", file=sys.stderr)
    for sheet_name, schema in all_schemas.items():
        field_count = schema.get('field_count', 0)
        print(f"  - {sheet_name}: {field_count} fields", file=sys.stderr)

if __name__ == '__main__':
    main()

