      -- Option 1: Separate datasets per tenant (cleaner isolation)
CREATE SCHEMA `jha-datalake.client_12345_payments`;
CREATE SCHEMA `jha-datalake.client_67890_payments`;
CREATE SCHEMA `jha-datalake.consortium_analytics`;  -- Shared, anonymized

-- Option 2: Single table with tenant_id (more efficient for consortium queries)
CREATE TABLE `jha-datalake.payments_curated.transactions` (
  tenant_id STRING NOT NULL,
  transaction_id STRING NOT NULL,
  transaction_timestamp TIMESTAMP NOT NULL,
  amount NUMERIC,
  merchant_id STRING,
  -- ... other fields
  _ingestion_timestamp TIMESTAMP,
  _source_system STRING
)
PARTITION BY DATE(transaction_timestamp)
CLUSTER BY tenant_id, merchant_id;

-- Row-level security for tenant isolation
CREATE ROW ACCESS POLICY tenant_filter
ON `jha-datalake.payments_curated.transactions`
GRANT TO ('serviceAccount:client-12345@jha.iam.gserviceaccount.com')
FILTER USING (tenant_id = 'client_12345');
```

**Recommendation:** Start with Option 2 for consortium analytics capability, use row-level security policies for isolation.

## JHKnow & ARCU Integration Planning

### JHKnow (Jack Henry's Business Intelligence Product)
**Current State Understanding:**
- Existing analytics/reporting for FI clients
- Likely has curated datasets, pre-built reports
- Established user base and access patterns

**Integration Approach:**
- **Phase 2 (Months 7-12):** Lift-and-shift existing JHKnow data pipelines to GCP
- Migrate from legacy data warehouse to BigQuery
- Preserve existing report definitions, translate to Looker
- Add JHKnow data to consortium pool (with consent)

**Data Sources from JHKnow:**
- Core banking data (accounts, customers, balances)
- Loan portfolios (originations, servicing, performance)
- Deposit products (checking, savings, CDs)
- Historical analytics data

**Technical Pattern:**
```
Legacy JHKnow → Cloud Data Fusion connectors → GCS staging → BigQuery
                                                              ↓
                                                    Unified customer/account view
                                                              ↓
                                                    Combined with payment data