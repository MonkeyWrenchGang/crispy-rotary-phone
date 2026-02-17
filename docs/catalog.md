Dataset: payments_features.fraud_signals
Description: Real-time fraud risk features from payment transactions
Owner: Data Science Team
Sensitivity: Confidential - Client Data
Update Frequency: Real-time streaming
Schema: [30 features listed with descriptions]
Lineage: payment_systems.authorizations → feature_engineering_pipeline → fraud_signals
Quality Score: 98.5% (last 7 days)
Access: Request access (auto-approved for fraud analysts)
```

**2. API Marketplace**

**Account APIs:**
```
GET /v1/accounts/{account_id}
GET /v1/accounts/{account_id}/transactions
GET /v1/accounts/{account_id}/balance-history
POST /v1/accounts/search
```

**Customer APIs:**
```
GET /v1/customers/{customer_id}
GET /v1/customers/{customer_id}/accounts
GET /v1/customers/{customer_id}/relationships
POST /v1/customers/search
```

**Household APIs:**
```
GET /v1/households/{household_id}
GET /v1/households/{household_id}/members
GET /v1/households/{household_id}/aggregated-balances
```

**Benchmark/Analytics APIs:**
```
GET /v1/benchmarks/fraud-rates?asset_class=100M-500M&period=2024-Q4
GET /v1/benchmarks/digital-adoption?peer_group=credit-unions
GET /v1/insights/payment-trends?mcc_code=5411&lookback_days=90