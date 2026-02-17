CREATE TABLE `jha-datalake.audit.api_access_log` (
  request_id STRING,
  timestamp TIMESTAMP,
  tenant_id STRING,
  user_id STRING,
  api_endpoint STRING,
  http_method STRING,
  response_code INT64,
  records_returned INT64,
  pii_accessed BOOL,
  _partition_date DATE
)
PARTITION BY _partition_date
CLUSTER BY tenant_id;
```

**Retention Policy:**
- Audit logs: 7 years (regulatory requirement)
- Transaction data: per client contract (typically 5-7 years)
- Model training data: 3 years
- API logs: 1 year

## Portal UI/UX - Wireframe Concepts

### Landing Page (Post-Login)
```
┌─────────────────────────────────────────────────────────┐
│  [Jack Henry Data Hub]           [User: Jane@Bank.com]  │
├─────────────────────────────────────────────────────────┤
│  Dashboard  │  Data Catalog  │  APIs  │  Benchmarks     │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Quick Actions:                                          │
│  [📊 View Fraud Benchmarks]  [🔍 Search Datasets]       │
│  [🔑 Generate API Key]       [📖 API Documentation]     │
│                                                          │
│  Recent Activity:                                        │
│  - API: 45,234 calls today (45% of quota)               │
│  - New dataset available: Payment Trends Q4 2024        │
│  - Benchmark update: Your fraud rate improved 12%       │
│                                                          │
│  Popular Datasets:                                       │
│  1. payments_features.fraud_signals                      │
│  2. benchmarks.digital_adoption                          │
│  3. external_data.ffiec_call_reports                     │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### Data Catalog Page
```
┌─────────────────────────────────────────────────────────┐
│  Data Catalog                              [🔍 Search]   │
├──────────┬──────────────────────────────────────────────┤
│ Filters  │  Results (234 datasets)                      │
│          │                                               │
│ Domain:  │  📊 payments_features.fraud_signals           │
│ ☑ Pay    │  Real-time fraud risk features                │
│ ☐ Core   │  Owner: Data Science │ Updated: Real-time    │
│ ☐ Loans  │  [View Schema] [Request Access] [Preview]    │
│          │                                               │
│ Sens.:   │  ─────────────────────────────────────────   │
│ ☐ Public │                                               │
│ ☑ Conf.  │  📈 benchmarks.fraud_rates                    │
│ ☐ Restr. │  Industry fraud benchmarks by peer group      │
│          │  Owner: Analytics │ Updated: Daily            │
│ Update:  │  [View Schema] [Access Granted] [Preview]    │
│ ☑ Real   │                                               │
│ ☑ Daily  │  ─────────────────────────────────────────   │
│ ☐ Weekly │                                               │
│          │  🏛️ external_data.ffiec_call_reports          │
│          │  Quarterly bank financial statements          │
│          │  Owner: External Data │ Updated: Quarterly    │
│          │  [View Schema] [Access Granted] [Preview]    │
│          │                                               │
└──────────┴──────────────────────────────────────────────┘
```

### API Marketplace Page
```
┌─────────────────────────────────────────────────────────┐
│  API Marketplace                Your Plan: Professional  │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Active APIs:                    Usage Today: 12,458 /   │
│                                  100,000 calls           │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Payments API                             [Active]   │ │
│  │ Real-time fraud scoring, transaction data           │ │
│  │ [📖 Docs] [🔑 Keys] [📊 Usage] [⚙️ Settings]        │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Benchmarks API                           [Active]   │ │
│  │ Industry peer comparisons and trends                │ │
│  │ [📖 Docs] [🔑 Keys] [📊 Usage] [⚙️ Settings]        │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  Available APIs:                                         │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Credit Decision API                   [Subscribe]   │ │
│  │ Alternative credit scoring and decisioning          │ │
│  │ Pricing: $0.10/call │ [Learn More]                  │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
└─────────────────────────────────────────────────────────┘