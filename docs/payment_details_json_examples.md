# Payment Details JSON Structure Examples

This document provides examples of the `payment_details` JSONB column structure for each payment type in the `unified_payment_transactions` table.

## ACH Payment Details

```json
{
  "trace_number": "123456789012345",
  "batch_number": "BATCH001",
  "file_id": "FILE20260101",
  "transaction_code": "PPD",
  "entry_class_code": "PPD",
  "transaction_type": "CR",
  "same_day_flag": false,
  "originator_id": "ORIG123",
  "originator_routing_number": "123456789",
  "receiver_account_type": "Checking",
  "company_entry_description": "PAYROLL",
  "addenda_record_indicator": false,
  "addenda_information": null,
  "return_reason_code": null,
  "return_date": null,
  "noc_code": null
}
```

## Wire Payment Details

```json
{
  "wire_reference_number": "WIRE20260101001",
  "wire_type": "DOMESTIC",
  "beneficiary_address": "123 Main St, City, ST 12345",
  "beneficiary_country": "US",
  "intermediary_bank": null,
  "intermediary_bank_routing": null,
  "beneficiary_bank": "BENEFICIARY BANK",
  "beneficiary_bank_routing": "987654321",
  "sender_reference": "REF123456",
  "beneficiary_reference": "BENEF789",
  "payment_instruction": "Payment for services",
  "charges": "OUR"
}
```

## Card Payment Details

```json
{
  "card_type": "DEBIT",
  "card_brand": "VISA",
  "card_entry_mode": "CHIP",
  "merchant_category_code": "5411",
  "merchant_name": "GROCERY STORE",
  "merchant_id": "MERCH123",
  "authorization_code": "AUTH456",
  "transaction_type": "AUTHORIZATION",
  "card_last_four": "1234",
  "expiration_date": "12/25",
  "cvv_present": false,
  "card_present": true,
  "emv_data": null,
  "pos_entry_mode": "05"
}
```

## Zelle Payment Details

```json
{
  "zelle_transaction_type": "P2P",
  "sender_email": "sender@example.com",
  "sender_phone": "+1234567890",
  "receiver_email": "receiver@example.com",
  "receiver_phone": "+1987654321",
  "memo": "Dinner payment",
  "request_id": "ZELLE123456",
  "network_reference": "NET789"
}
```

## RTP/FedNow Payment Details

```json
{
  "network_type": "RTP",
  "instant_payment_id": "INST123456",
  "request_id": "REQ789",
  "requested_execution_date": "2026-01-01",
  "end_to_end_id": "E2E123",
  "instruction_id": "INST456",
  "remittance_information": "Invoice payment",
  "purpose_code": "SALA",
  "regulatory_reporting": null,
  "charge_bearer": "DEBT"
}
```

## Check/RDC Payment Details

```json
{
  "check_number": "1234",
  "check_type": "PERSONAL",
  "micr_line": "123456789:123456:123456789",
  "deposit_method": "RDC",
  "front_image_url": "s3://bucket/front.jpg",
  "back_image_url": "s3://bucket/back.jpg",
  "check_amount": 1000.00,
  "deposit_account_type": "Checking",
  "deposit_slip_number": "DS001",
  "processing_date": "2026-01-01",
  "reject_reason": null
}
```

## BillPay Payment Details

```json
{
  "bill_pay_type": "ELECTRONIC",
  "payee_name": "UTILITY COMPANY",
  "payee_id": "PAYEE123",
  "account_number": "ACC789",
  "payment_method": "ACH",
  "scheduled_date": "2026-01-15",
  "delivery_date": "2026-01-15",
  "confirmation_number": "BP123456",
  "memo": "Monthly utility payment",
  "recurring_payment_id": null,
  "bill_presentment": false
}
```

## Query Examples

### Query ACH transactions with trace number

```sql
SELECT 
    transaction_id,
    payment_type,
    amount,
    payment_details->>'trace_number' as trace_number,
    payment_details->>'entry_class_code' as sec_code
FROM unified_payment_transactions
WHERE payment_type = 'ACH'
  AND payment_details->>'trace_number' = '123456789012345';
```

### Query card transactions by merchant

```sql
SELECT 
    transaction_id,
    amount,
    payment_details->>'merchant_name' as merchant,
    payment_details->>'merchant_category_code' as mcc
FROM unified_payment_transactions
WHERE payment_type = 'CARD'
  AND payment_details->>'merchant_category_code' = '5411';
```

### Query all transactions with return/reject codes

```sql
SELECT 
    transaction_id,
    payment_type,
    status,
    payment_details->>'return_reason_code' as return_code,
    payment_details->>'reject_reason' as reject_reason
FROM unified_payment_transactions
WHERE payment_details ? 'return_reason_code' 
   OR payment_details ? 'reject_reason';
```

### Query using JSON path expressions

```sql
-- Find ACH transactions with same-day flag
SELECT 
    transaction_id,
    amount,
    payment_details->>'same_day_flag'::boolean as same_day
FROM unified_payment_transactions
WHERE payment_type = 'ACH'
  AND (payment_details->>'same_day_flag')::boolean = true;
```

## JSON Schema Validation

For PostgreSQL, you can add JSON schema validation using CHECK constraints:

```sql
-- Example: Validate ACH payment_details structure
ALTER TABLE unified_payment_transactions 
ADD CONSTRAINT chk_ach_payment_details 
CHECK (
    payment_type != 'ACH' OR (
        payment_details ? 'trace_number' AND
        payment_details ? 'entry_class_code' AND
        payment_details ? 'transaction_type'
    )
);
```

## Indexing JSON Fields

Create indexes on frequently queried JSON fields:

```sql
-- Index on trace_number for ACH transactions
CREATE INDEX idx_ach_trace_number 
ON unified_payment_transactions 
USING BTREE ((payment_details->>'trace_number'))
WHERE payment_type = 'ACH';

-- Index on merchant_category_code for card transactions
CREATE INDEX idx_card_mcc 
ON unified_payment_transactions 
USING BTREE ((payment_details->>'merchant_category_code'))
WHERE payment_type = 'CARD';
```


