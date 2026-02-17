# Unified Payment Database Schema Ideas

**Date:** February 15, 2026
**Based On:** Jack Henry payment products research and existing JHBI schemas

---

## Table of Contents

1. [Multi-Dimensional Star Schema Approach](#1-multi-dimensional-star-schema-approach)
2. [Event Sourcing with Temporal Tables](#2-event-sourcing-with-temporal-tables)
3. [Graph Database for Payment Networks](#3-graph-database-for-payment-networks)
4. [Hybrid Columnar Store for Analytics](#4-hybrid-columnar-store-for-analytics)
5. [Multi-Rail Routing Intelligence Schema](#5-multi-rail-routing-intelligence-schema)
6. [Fraud Detection Feature Store](#6-fraud-detection-feature-store)
7. [Real-Time Streaming Materialized Views](#7-real-time-streaming-materialized-views)

---

## 1. Multi-Dimensional Star Schema Approach

### Concept
Organize payment data in a classic star schema optimized for analytical queries across multiple dimensions (rail, product, FI, time, geography).

### Schema Design

```sql
-- Fact Table: Payment Transactions
CREATE TABLE fact_payment_transactions (
    -- Surrogate Key
    transaction_key BIGINT PRIMARY KEY,

    -- Dimension Foreign Keys
    payment_rail_key INT NOT NULL,
    payment_type_key INT NOT NULL,
    source_product_key INT NOT NULL,
    financial_institution_key INT NOT NULL,
    originating_party_key BIGINT,
    beneficiary_party_key BIGINT,
    date_key INT NOT NULL,
    time_key INT NOT NULL,
    status_key INT NOT NULL,
    channel_key INT,

    -- Degenerate Dimensions (transaction-level attributes)
    transaction_id VARCHAR(255) NOT NULL,
    source_transaction_id VARCHAR(255) NOT NULL,

    -- Facts (Measures)
    amount NUMERIC(18,2) NOT NULL,
    fee_amount NUMERIC(12,4),
    processing_time_seconds INT,
    settlement_time_hours NUMERIC(8,2),

    -- Timestamps
    initiated_timestamp TIMESTAMP NOT NULL,
    settled_timestamp TIMESTAMP,

    -- Audit
    cdc_timestamp TIMESTAMP NOT NULL,
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_rail FOREIGN KEY (payment_rail_key)
        REFERENCES dim_payment_rail(payment_rail_key),
    CONSTRAINT fk_type FOREIGN KEY (payment_type_key)
        REFERENCES dim_payment_type(payment_type_key),
    CONSTRAINT fk_product FOREIGN KEY (source_product_key)
        REFERENCES dim_source_product(source_product_key),
    CONSTRAINT fk_fi FOREIGN KEY (financial_institution_key)
        REFERENCES dim_financial_institution(financial_institution_key),
    CONSTRAINT fk_date FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),
    CONSTRAINT fk_time FOREIGN KEY (time_key)
        REFERENCES dim_time(time_key),
    CONSTRAINT fk_status FOREIGN KEY (status_key)
        REFERENCES dim_status(status_key)
);

-- Dimension: Payment Rail
CREATE TABLE dim_payment_rail (
    payment_rail_key INT PRIMARY KEY,
    rail_code VARCHAR(50) NOT NULL,
    rail_name VARCHAR(255) NOT NULL,
    rail_operator VARCHAR(255),
    rail_type VARCHAR(50), -- BATCH, REALTIME, INSTANT
    settlement_speed VARCHAR(50), -- STANDARD, SAME_DAY, INSTANT
    availability VARCHAR(50), -- BUSINESS_HOURS, 24_7_365
    is_domestic BOOLEAN,
    is_international BOOLEAN,
    effective_date DATE NOT NULL,
    expiration_date DATE,
    is_current BOOLEAN DEFAULT TRUE
);

-- Dimension: Payment Type (SCD Type 2)
CREATE TABLE dim_payment_type (
    payment_type_key INT PRIMARY KEY,
    payment_type_code VARCHAR(50) NOT NULL,
    payment_type_name VARCHAR(255) NOT NULL,
    payment_subtype_code VARCHAR(50),
    payment_subtype_name VARCHAR(255),
    category VARCHAR(100), -- CREDIT_PUSH, DEBIT_PULL, etc.
    use_case VARCHAR(255),
    typical_amount_range VARCHAR(50),
    effective_date DATE NOT NULL,
    expiration_date DATE,
    is_current BOOLEAN DEFAULT TRUE
);

-- Dimension: Source Product
CREATE TABLE dim_source_product (
    source_product_key INT PRIMARY KEY,
    product_code VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    product_family VARCHAR(100), -- IPAY, PAYCENTER, PAYRAILZ, EPS, CPS, WIRES
    vendor VARCHAR(100) DEFAULT 'Jack Henry',
    deployment_type VARCHAR(50), -- CLOUD, ON_PREMISE, HYBRID
    version VARCHAR(50),
    effective_date DATE NOT NULL,
    expiration_date DATE,
    is_current BOOLEAN DEFAULT TRUE
);

-- Dimension: Financial Institution (Multi-Tenant)
CREATE TABLE dim_financial_institution (
    financial_institution_key INT PRIMARY KEY,
    fi_id VARCHAR(100) NOT NULL,
    fi_name VARCHAR(255) NOT NULL,
    fi_type VARCHAR(50), -- BANK, CREDIT_UNION, FINTECH
    asset_size_category VARCHAR(50),
    routing_number VARCHAR(9),
    region VARCHAR(100),
    state VARCHAR(2),
    country VARCHAR(3) DEFAULT 'USA',
    core_system VARCHAR(100), -- SILVERLAKE, CORE_DIRECTOR, EPISYS, CRUISE
    onboarding_date DATE,
    effective_date DATE NOT NULL,
    expiration_date DATE,
    is_active BOOLEAN DEFAULT TRUE
);

-- Dimension: Date (Pre-populated)
CREATE TABLE dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL,
    day_of_week VARCHAR(10),
    day_of_month INT,
    day_of_year INT,
    week_of_year INT,
    month INT,
    month_name VARCHAR(10),
    quarter INT,
    year INT,
    is_weekend BOOLEAN,
    is_holiday BOOLEAN,
    holiday_name VARCHAR(100),
    is_business_day BOOLEAN,
    fiscal_year INT,
    fiscal_quarter INT
);

-- Dimension: Time (Pre-populated with 1-second granularity)
CREATE TABLE dim_time (
    time_key INT PRIMARY KEY,
    full_time TIME NOT NULL,
    hour INT,
    minute INT,
    second INT,
    hour_12 INT,
    am_pm VARCHAR(2),
    business_hour_flag BOOLEAN,
    time_of_day VARCHAR(20) -- MORNING, AFTERNOON, EVENING, NIGHT
);

-- Dimension: Status
CREATE TABLE dim_status (
    status_key INT PRIMARY KEY,
    status_code VARCHAR(50) NOT NULL,
    status_name VARCHAR(255) NOT NULL,
    status_category VARCHAR(50), -- PENDING, SUCCESS, FAILED, RETURNED
    is_terminal BOOLEAN,
    requires_action BOOLEAN,
    effective_date DATE NOT NULL,
    expiration_date DATE,
    is_current BOOLEAN DEFAULT TRUE
);

-- Bridge Table: Payment Details (For Type-Specific Attributes)
CREATE TABLE bridge_payment_details (
    transaction_key BIGINT NOT NULL,
    detail_type VARCHAR(50) NOT NULL,
    detail_key VARCHAR(100) NOT NULL,
    detail_value TEXT,
    detail_data_type VARCHAR(50),
    CONSTRAINT pk_payment_details PRIMARY KEY (transaction_key, detail_type, detail_key),
    CONSTRAINT fk_transaction FOREIGN KEY (transaction_key)
        REFERENCES fact_payment_transactions(transaction_key)
);
```

### Benefits
- **Optimized for Analytics:** Star schema enables fast aggregations across any dimension
- **Slowly Changing Dimensions:** Track historical changes to rails, types, products
- **Multi-tenant Ready:** FI dimension isolates data while enabling cross-FI analytics
- **Pre-aggregation Friendly:** Easy to create summary tables for common queries

### Use Cases
- Executive dashboards (volume by rail, by FI, by product)
- Trend analysis (payment type adoption over time)
- Comparative analytics (FI performance benchmarking)

---

## 2. Event Sourcing with Temporal Tables

### Concept
Model payment transactions as immutable event sequences, capturing every state change as a separate event.

### Schema Design

```sql
-- Event Stream: Payment Events
CREATE TABLE payment_event_stream (
    event_id BIGINT PRIMARY KEY,
    aggregate_id VARCHAR(255) NOT NULL, -- Transaction ID
    event_type VARCHAR(100) NOT NULL,
    event_version INT NOT NULL,
    event_timestamp TIMESTAMP NOT NULL,

    -- Event Metadata
    source_system VARCHAR(100) NOT NULL,
    correlation_id VARCHAR(255),
    causation_id VARCHAR(255),
    user_id VARCHAR(255),

    -- Event Payload
    event_data JSONB NOT NULL,

    -- Audit
    recorded_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Indexing
    CONSTRAINT idx_aggregate_version UNIQUE (aggregate_id, event_version)
);

CREATE INDEX idx_event_type ON payment_event_stream(event_type);
CREATE INDEX idx_event_timestamp ON payment_event_stream(event_timestamp);
CREATE INDEX idx_aggregate_id ON payment_event_stream(aggregate_id);

-- Materialized View: Current Payment State (Projection)
CREATE MATERIALIZED VIEW payment_current_state AS
SELECT
    aggregate_id as transaction_id,

    -- Latest event details
    MAX(event_id) FILTER (WHERE event_type = 'PAYMENT_INITIATED') as initiated_event_id,
    MAX(event_timestamp) FILTER (WHERE event_type = 'PAYMENT_INITIATED') as initiated_timestamp,

    MAX(event_id) FILTER (WHERE event_type = 'PAYMENT_SUBMITTED') as submitted_event_id,
    MAX(event_timestamp) FILTER (WHERE event_type = 'PAYMENT_SUBMITTED') as submitted_timestamp,

    MAX(event_id) FILTER (WHERE event_type = 'PAYMENT_SETTLED') as settled_event_id,
    MAX(event_timestamp) FILTER (WHERE event_type = 'PAYMENT_SETTLED') as settled_timestamp,

    -- Current status
    FIRST_VALUE(event_type) OVER (
        PARTITION BY aggregate_id
        ORDER BY event_timestamp DESC
    ) as current_status,

    -- Aggregated data from events
    (SELECT event_data->>'amount'
     FROM payment_event_stream
     WHERE aggregate_id = pes.aggregate_id
       AND event_type = 'PAYMENT_INITIATED'
     LIMIT 1)::NUMERIC as amount,

    (SELECT event_data->>'payment_type'
     FROM payment_event_stream
     WHERE aggregate_id = pes.aggregate_id
       AND event_type = 'PAYMENT_INITIATED'
     LIMIT 1) as payment_type,

    -- Event count
    COUNT(*) as event_count,
    MAX(event_timestamp) as last_updated

FROM payment_event_stream pes
GROUP BY aggregate_id;

-- Temporal History Table: Track All Changes
CREATE TABLE payment_transaction_history (
    history_id BIGSERIAL PRIMARY KEY,
    transaction_id VARCHAR(255) NOT NULL,

    -- All transaction fields
    payment_type VARCHAR(50),
    amount NUMERIC(18,2),
    status VARCHAR(50),
    payment_details JSONB,

    -- Temporal tracking
    valid_from TIMESTAMP NOT NULL,
    valid_to TIMESTAMP,
    is_current BOOLEAN DEFAULT FALSE,

    -- Audit
    modified_by VARCHAR(255),
    modification_reason TEXT,

    CONSTRAINT idx_transaction_temporal UNIQUE (transaction_id, valid_from)
);

CREATE INDEX idx_current_records ON payment_transaction_history(transaction_id, is_current)
WHERE is_current = TRUE;

-- Event Type Catalog
CREATE TABLE event_type_catalog (
    event_type_id INT PRIMARY KEY,
    event_type_code VARCHAR(100) NOT NULL,
    event_category VARCHAR(50), -- LIFECYCLE, COMPLIANCE, FRAUD, STATUS_CHANGE
    event_description TEXT,
    event_schema JSONB, -- JSON Schema for validation
    is_state_changing BOOLEAN,
    typical_sequence_order INT
);
```

### Event Type Examples
```json
{
  "event_types": [
    {
      "code": "PAYMENT_INITIATED",
      "category": "LIFECYCLE",
      "schema": {
        "amount": "number",
        "payment_type": "string",
        "originator": "object",
        "beneficiary": "object"
      }
    },
    {
      "code": "PAYMENT_ROUTED",
      "category": "LIFECYCLE",
      "schema": {
        "selected_rail": "string",
        "routing_reason": "string",
        "alternative_rails": "array"
      }
    },
    {
      "code": "FRAUD_SCREENING_COMPLETED",
      "category": "COMPLIANCE",
      "schema": {
        "screening_result": "string",
        "risk_score": "number",
        "flagged_rules": "array"
      }
    },
    {
      "code": "PAYMENT_SETTLED",
      "category": "LIFECYCLE",
      "schema": {
        "settlement_amount": "number",
        "settlement_timestamp": "datetime",
        "settlement_reference": "string"
      }
    }
  ]
}
```

### Benefits
- **Complete Audit Trail:** Every change is captured as an immutable event
- **Temporal Queries:** Query state at any point in time
- **Event Replay:** Reconstruct state by replaying events
- **Debugging:** Understand exactly what happened and when

### Use Cases
- Regulatory compliance audits (show transaction state at audit date)
- Debugging failed transactions (replay event sequence)
- Analytics on payment lifecycle patterns

---

## 3. Graph Database for Payment Networks

### Concept
Model payments as a graph showing relationships between parties, accounts, FIs, and transactions.

### Schema Design (Neo4j/Cypher Style)

```cypher
// Node: Financial Institution
CREATE (fi:FinancialInstitution {
    fi_id: 'FI_12345',
    name: 'Community Bank',
    routing_number: '021000021',
    asset_size: 5000000000,
    type: 'BANK',
    region: 'NORTHEAST'
})

// Node: Account
CREATE (acct:Account {
    account_id: 'ACCT_TOKEN_001',
    account_type: 'CHECKING',
    opened_date: '2020-01-15',
    status: 'ACTIVE'
})

// Node: Party (Individual or Business)
CREATE (party:Party {
    party_id: 'PARTY_001',
    party_type: 'INDIVIDUAL',
    risk_score: 15,
    kyc_verified: true,
    verification_date: '2020-01-20'
})

// Node: Transaction
CREATE (txn:Transaction {
    transaction_id: 'TXN_20260215_001',
    payment_type: 'ACH_CREDIT',
    amount: 1500.00,
    timestamp: '2026-02-15T14:30:00Z',
    status: 'SETTLED'
})

// Relationships
CREATE (party)-[:OWNS]->(acct)
CREATE (acct)-[:HELD_AT]->(fi)
CREATE (txn)-[:FROM_ACCOUNT]->(acct_orig)
CREATE (txn)-[:TO_ACCOUNT]->(acct_ben)
CREATE (txn)-[:INITIATED_BY]->(party)
CREATE (txn)-[:PROCESSED_BY]->(fi)

// Relationship with Properties
CREATE (acct1)-[:SENT {
    transaction_id: 'TXN_001',
    amount: 1500.00,
    timestamp: '2026-02-15T14:30:00Z'
}]->(acct2)
```

### Graph Schema (PostgreSQL + Apache AGE)

```sql
-- Enable Apache AGE extension
CREATE EXTENSION IF NOT EXISTS age;
LOAD 'age';
SET search_path = ag_catalog, "$user", public;

-- Create graph
SELECT create_graph('payment_network');

-- Node Type: Financial Institution
CREATE TABLE graph_nodes_fi (
    node_id BIGSERIAL PRIMARY KEY,
    fi_id VARCHAR(100) NOT NULL,
    properties JSONB NOT NULL
);

-- Node Type: Account
CREATE TABLE graph_nodes_account (
    node_id BIGSERIAL PRIMARY KEY,
    account_token VARCHAR(255) NOT NULL,
    properties JSONB NOT NULL
);

-- Node Type: Transaction
CREATE TABLE graph_nodes_transaction (
    node_id BIGSERIAL PRIMARY KEY,
    transaction_id VARCHAR(255) NOT NULL,
    properties JSONB NOT NULL
);

-- Edge Type: Payment Flow
CREATE TABLE graph_edges_payment_flow (
    edge_id BIGSERIAL PRIMARY KEY,
    from_node_id BIGINT NOT NULL,
    to_node_id BIGINT NOT NULL,
    relationship_type VARCHAR(50) NOT NULL,
    properties JSONB,
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_edge_from ON graph_edges_payment_flow(from_node_id);
CREATE INDEX idx_edge_to ON graph_edges_payment_flow(to_node_id);
```

### Graph Query Examples

```cypher
// Find all transactions between two FIs
MATCH (fi1:FinancialInstitution {fi_id: 'FI_001'})
      -[:PROCESSED_OUTBOUND]->(txn:Transaction)
      -[:PROCESSED_INBOUND]->(fi2:FinancialInstitution {fi_id: 'FI_002'})
RETURN txn.transaction_id, txn.amount, txn.timestamp
ORDER BY txn.timestamp DESC

// Find circular payment patterns (potential fraud)
MATCH path = (acct1:Account)-[:SENT*3..5]-(acct1)
WHERE all(r IN relationships(path) WHERE r.amount > 5000)
RETURN path, length(path) as hops

// Find high-risk party networks
MATCH (party:Party {risk_score: > 80})
      -[:OWNS]->(acct:Account)
      -[:SENT]-(other_acct:Account)
      <-[:OWNS]-(other_party:Party)
RETURN party, other_party, COUNT(other_acct) as connection_count
ORDER BY connection_count DESC
```

### Benefits
- **Network Analysis:** Identify payment patterns, hubs, and suspicious clusters
- **Fraud Detection:** Detect circular flows, mule accounts, layering
- **Relationship Insights:** Understand party-to-party payment networks

---

## 4. Hybrid Columnar Store for Analytics

### Concept
Use columnar storage for high-performance analytics on massive payment datasets.

### Schema Design (BigQuery/Snowflake)

```sql
-- Main Table: Payment Transactions (Columnar Storage)
CREATE TABLE payment_transactions_columnar (
    -- Clustering Keys (for partitioning)
    transaction_date DATE NOT NULL,
    financial_institution_id STRING NOT NULL,

    -- Identity
    transaction_id STRING NOT NULL,
    source_transaction_id STRING NOT NULL,

    -- Classification
    payment_rail STRING NOT NULL,
    payment_type STRING NOT NULL,
    payment_subtype STRING,

    -- Amounts (Separate columns for better compression)
    amount_whole INT64,
    amount_decimal INT64,
    amount NUMERIC(18,2) AS (amount_whole + amount_decimal / 100.0) STORED,

    fee_amount NUMERIC(12,4),

    -- Timeline (Separate date and time for better compression)
    initiated_date DATE,
    initiated_time TIME,
    initiated_timestamp TIMESTAMP AS (
        TIMESTAMP(CONCAT(CAST(initiated_date AS STRING), ' ', CAST(initiated_time AS STRING)))
    ) STORED,

    settled_date DATE,
    settled_time TIME,
    settled_timestamp TIMESTAMP AS (
        TIMESTAMP(CONCAT(CAST(settled_date AS STRING), ' ', CAST(settled_time AS STRING)))
    ) STORED,

    -- Metrics (Pre-calculated for fast aggregation)
    settlement_time_seconds INT64,
    settlement_time_hours NUMERIC(8,2),

    -- Status
    status STRING NOT NULL,
    status_category STRING, -- DENORMALIZED for performance

    -- Party Info (Tokenized)
    originator_party_token STRING,
    beneficiary_party_token STRING,

    -- Nested/Repeated Fields (BigQuery specific)
    payment_details STRUCT<
        ach_trace_number STRING,
        entry_class_code STRING,
        wire_reference STRING,
        card_auth_code STRING,
        zelle_reference STRING
    >,

    fees ARRAY<STRUCT<
        fee_type STRING,
        fee_amount NUMERIC(12,4),
        fee_description STRING
    >>,

    compliance_checks ARRAY<STRUCT<
        check_type STRING,
        check_result STRING,
        check_timestamp TIMESTAMP
    >>,

    -- CDC Metadata
    cdc_timestamp TIMESTAMP NOT NULL,
    cdc_operation STRING NOT NULL
)
PARTITION BY transaction_date
CLUSTER BY financial_institution_id, payment_type;

-- Materialized Aggregate Table
CREATE MATERIALIZED VIEW payment_daily_summary AS
SELECT
    transaction_date,
    financial_institution_id,
    payment_rail,
    payment_type,
    status_category,

    COUNT(*) as transaction_count,
    SUM(amount) as total_amount,
    AVG(amount) as avg_amount,
    MIN(amount) as min_amount,
    MAX(amount) as max_amount,

    SUM(fee_amount) as total_fees,

    AVG(settlement_time_hours) as avg_settlement_hours,

    COUNT(DISTINCT originator_party_token) as unique_originators,
    COUNT(DISTINCT beneficiary_party_token) as unique_beneficiaries,

    -- Success rate
    COUNTIF(status_category = 'SUCCESS') as successful_count,
    COUNTIF(status_category = 'FAILED') as failed_count,
    ROUND(100.0 * COUNTIF(status_category = 'SUCCESS') / COUNT(*), 2) as success_rate_pct

FROM payment_transactions_columnar
GROUP BY
    transaction_date,
    financial_institution_id,
    payment_rail,
    payment_type,
    status_category;
```

### Benefits
- **Massive Compression:** Columnar storage compresses similar values efficiently
- **Fast Aggregations:** Scan only needed columns, not entire rows
- **Nested Data:** Store complex structures without joins
- **Partitioning:** Time-based partitions reduce scan costs

### Use Cases
- Large-scale analytics (billions of transactions)
- Real-time dashboards (query pre-aggregated summaries)
- Regulatory reporting (full data scans)

---

## 5. Multi-Rail Routing Intelligence Schema

### Concept
Capture routing decisions made by PayCenter's "Rail Finder" to optimize future routing.

### Schema Design

```sql
-- Table: Rail Routing Decision
CREATE TABLE rail_routing_decisions (
    routing_decision_id BIGSERIAL PRIMARY KEY,
    transaction_id VARCHAR(255) NOT NULL,

    -- Request Context
    requested_timestamp TIMESTAMP NOT NULL,
    payment_amount NUMERIC(18,2) NOT NULL,
    urgency_level VARCHAR(50), -- STANDARD, URGENT, EMERGENCY
    business_priority VARCHAR(50), -- LOW_COST, FAST, RELIABLE

    -- Originating & Beneficiary FI
    originating_fi_id VARCHAR(100) NOT NULL,
    beneficiary_fi_id VARCHAR(100) NOT NULL,

    -- Available Rails
    available_rails JSONB NOT NULL, -- Array of {rail, cost, speed, availability}

    -- Routing Decision
    selected_rail VARCHAR(50) NOT NULL,
    selection_reason VARCHAR(255),
    selection_algorithm VARCHAR(100), -- RULE_BASED, ML_MODEL, MANUAL
    model_version VARCHAR(50),

    -- Alternative Rails Considered
    alternatives_considered JSONB,

    -- Outcome
    routing_success BOOLEAN,
    actual_settlement_time_seconds INT,
    actual_cost NUMERIC(12,4),

    -- Feedback
    user_satisfaction_score INT, -- 1-5
    routing_errors JSONB,

    -- Audit
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_routing_fi_pair ON rail_routing_decisions(originating_fi_id, beneficiary_fi_id);
CREATE INDEX idx_routing_rail ON rail_routing_decisions(selected_rail);
CREATE INDEX idx_routing_timestamp ON rail_routing_decisions(requested_timestamp);

-- Table: Rail Availability & Performance
CREATE TABLE rail_performance_metrics (
    metric_id BIGSERIAL PRIMARY KEY,
    rail_code VARCHAR(50) NOT NULL,
    metric_timestamp TIMESTAMP NOT NULL,
    time_window VARCHAR(50), -- 5MIN, 15MIN, 1HOUR, 1DAY

    -- Availability
    uptime_percentage NUMERIC(5,2),
    error_rate_percentage NUMERIC(5,2),

    -- Performance
    avg_settlement_seconds INT,
    p50_settlement_seconds INT,
    p95_settlement_seconds INT,
    p99_settlement_seconds INT,

    -- Volume
    transaction_count INT,
    transaction_volume NUMERIC(18,2),

    -- Cost
    avg_cost_per_transaction NUMERIC(12,4),

    CONSTRAINT uk_rail_metric UNIQUE (rail_code, metric_timestamp, time_window)
);

-- Table: FI Pair Rail Preferences
CREATE TABLE fi_pair_rail_preferences (
    preference_id BIGSERIAL PRIMARY KEY,
    originating_fi_id VARCHAR(100) NOT NULL,
    beneficiary_fi_id VARCHAR(100) NOT NULL,

    -- Preferred Rails (in order)
    primary_rail VARCHAR(50) NOT NULL,
    secondary_rail VARCHAR(50),
    tertiary_rail VARCHAR(50),

    -- Routing Rules
    min_amount_for_instant NUMERIC(18,2),
    max_amount_for_ach NUMERIC(18,2),
    business_hours_only BOOLEAN DEFAULT FALSE,

    -- Success Metrics
    success_rate_last_30_days NUMERIC(5,2),
    avg_settlement_time_seconds INT,

    -- Timestamp
    effective_date DATE NOT NULL,
    expiration_date DATE,
    is_current BOOLEAN DEFAULT TRUE,

    CONSTRAINT uk_fi_pair UNIQUE (originating_fi_id, beneficiary_fi_id, effective_date)
);

-- Materialized View: Rail Routing Efficiency
CREATE MATERIALIZED VIEW rail_routing_efficiency AS
SELECT
    selected_rail,
    urgency_level,
    business_priority,

    COUNT(*) as total_decisions,
    SUM(CASE WHEN routing_success THEN 1 ELSE 0 END) as successful_routings,
    ROUND(100.0 * SUM(CASE WHEN routing_success THEN 1 ELSE 0 END) / COUNT(*), 2) as success_rate,

    AVG(actual_settlement_time_seconds) as avg_settlement_seconds,
    AVG(actual_cost) as avg_cost,
    AVG(user_satisfaction_score) as avg_satisfaction,

    -- Cost-effectiveness score
    ROUND(100.0 * AVG(user_satisfaction_score) / NULLIF(AVG(actual_cost), 0), 2) as cost_effectiveness_score

FROM rail_routing_decisions
WHERE routing_success = TRUE
GROUP BY selected_rail, urgency_level, business_priority;
```

### Benefits
- **Routing Optimization:** Learn from past decisions to improve future routing
- **Cost Minimization:** Track actual costs vs. expected costs
- **SLA Compliance:** Ensure selected rail meets urgency requirements
- **ML Training Data:** Feed routing decisions into ML models

### Use Cases
- PayCenter Rail Finder optimization
- Cost vs. speed trade-off analysis
- FI-to-FI routing pattern discovery

---

## 6. Fraud Detection Feature Store

### Concept
Pre-calculate fraud detection features for fast real-time scoring.

### Schema Design

```sql
-- Table: Transaction Features (Real-Time)
CREATE TABLE transaction_features_realtime (
    transaction_id VARCHAR(255) PRIMARY KEY,

    -- Identity
    party_id VARCHAR(255) NOT NULL,
    account_id VARCHAR(255) NOT NULL,
    fi_id VARCHAR(100) NOT NULL,

    -- Transaction Attributes
    amount NUMERIC(18,2) NOT NULL,
    payment_type VARCHAR(50) NOT NULL,
    channel VARCHAR(50),
    timestamp TIMESTAMP NOT NULL,

    -- Velocity Features (Pre-calculated)
    txn_count_last_hour INT,
    txn_count_last_day INT,
    txn_count_last_week INT,

    txn_volume_last_hour NUMERIC(18,2),
    txn_volume_last_day NUMERIC(18,2),
    txn_volume_last_week NUMERIC(18,2),

    -- Pattern Features
    is_first_time_beneficiary BOOLEAN,
    is_unusual_time_of_day BOOLEAN,
    is_unusual_amount BOOLEAN,
    is_round_amount BOOLEAN, -- 1000.00, 5000.00 are suspicious

    -- Behavioral Features
    days_since_account_opened INT,
    days_since_last_transaction INT,
    avg_transaction_amount NUMERIC(18,2),
    stddev_transaction_amount NUMERIC(18,2),

    -- Network Features
    beneficiary_risk_score INT,
    beneficiary_previous_transaction_count INT,
    common_beneficiary_rank INT, -- Is this a frequent beneficiary?

    -- Device/Channel Features
    device_fingerprint_hash VARCHAR(255),
    is_new_device BOOLEAN,
    ip_address_risk_score INT,

    -- Geolocation Features
    distance_from_usual_location_km NUMERIC(8,2),
    is_foreign_ip BOOLEAN,

    -- Calculated Risk Score
    fraud_risk_score NUMERIC(5,2),
    fraud_risk_category VARCHAR(20), -- LOW, MEDIUM, HIGH, CRITICAL

    -- Feature Timestamp
    features_calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_features_party ON transaction_features_realtime(party_id);
CREATE INDEX idx_features_account ON transaction_features_realtime(account_id);
CREATE INDEX idx_features_risk ON transaction_features_realtime(fraud_risk_category);

-- Table: Party Risk Profile
CREATE TABLE party_risk_profiles (
    party_id VARCHAR(255) PRIMARY KEY,

    -- Identity Verification
    kyc_verified BOOLEAN,
    kyc_verification_date DATE,
    identity_verification_score INT,

    -- Historical Behavior
    account_age_days INT,
    total_transactions INT,
    total_transaction_volume NUMERIC(18,2),

    -- Risk Indicators
    chargeback_count INT,
    returned_payment_count INT,
    fraud_incident_count INT,

    -- Calculated Risk Score
    overall_risk_score INT,
    risk_category VARCHAR(20),

    -- Watchlist Flags
    on_sanction_list BOOLEAN,
    on_pep_list BOOLEAN,
    on_fraud_watchlist BOOLEAN,

    -- Profile Updated
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: Account Behavioral Baseline
CREATE TABLE account_behavioral_baselines (
    account_id VARCHAR(255) PRIMARY KEY,

    -- Typical Patterns
    typical_transaction_count_per_day NUMERIC(8,2),
    typical_transaction_amount NUMERIC(18,2),
    typical_transaction_stddev NUMERIC(18,2),

    -- Timing Patterns
    typical_transaction_hours JSONB, -- Array of typical hours
    typical_transaction_days JSONB, -- Array of typical days of week

    -- Beneficiary Patterns
    unique_beneficiaries_count INT,
    most_common_beneficiaries JSONB, -- Array of {beneficiary_id, frequency}

    -- Geolocation Patterns
    typical_locations JSONB, -- Array of {city, state, country, frequency}

    -- Baseline Updated
    baseline_calculation_date DATE,
    baseline_based_on_days INT -- How many days of history
);

-- Materialized View: Real-Time Fraud Alerts
CREATE MATERIALIZED VIEW fraud_alerts_realtime AS
SELECT
    transaction_id,
    party_id,
    account_id,
    amount,
    payment_type,
    timestamp,
    fraud_risk_score,
    fraud_risk_category,

    -- Reason for alert
    CASE
        WHEN fraud_risk_score > 80 THEN 'CRITICAL_RISK'
        WHEN is_first_time_beneficiary AND amount > 5000 THEN 'FIRST_TIME_LARGE_AMOUNT'
        WHEN txn_count_last_hour > 10 THEN 'VELOCITY_SPIKE'
        WHEN is_unusual_time_of_day AND amount > 10000 THEN 'UNUSUAL_TIME_LARGE_AMOUNT'
        WHEN beneficiary_risk_score > 70 THEN 'HIGH_RISK_BENEFICIARY'
        ELSE 'OTHER'
    END as alert_reason,

    features_calculated_at

FROM transaction_features_realtime
WHERE fraud_risk_category IN ('HIGH', 'CRITICAL')
   OR fraud_risk_score > 60;
```

### Benefits
- **Real-Time Scoring:** Pre-calculated features enable sub-second fraud scoring
- **Velocity Checks:** Detect unusual transaction patterns immediately
- **Behavioral Baseline:** Compare current transaction to normal behavior
- **Network Analysis:** Leverage beneficiary risk scores

### Use Cases
- Financial Crimes Defender integration
- Payrailz Fraud Monitor
- Real-time transaction blocking

---

## 7. Real-Time Streaming Materialized Views

### Concept
Use streaming SQL to maintain real-time aggregates as CDC events arrive.

### Schema Design (Apache Kafka + ksqlDB)

```sql
-- Stream: Payment Events (Source)
CREATE STREAM payment_events_stream (
    transaction_id VARCHAR,
    payment_type VARCHAR,
    payment_rail VARCHAR,
    fi_id VARCHAR,
    amount DECIMAL(18,2),
    status VARCHAR,
    event_timestamp TIMESTAMP
) WITH (
    KAFKA_TOPIC='payment-events',
    VALUE_FORMAT='JSON',
    TIMESTAMP='event_timestamp'
);

-- Table: Real-Time Counts by FI and Rail
CREATE TABLE payment_counts_by_fi_rail_realtime AS
SELECT
    fi_id,
    payment_rail,
    WINDOWSTART as window_start,
    WINDOWEND as window_end,

    COUNT(*) as transaction_count,
    SUM(amount) as total_volume,
    AVG(amount) as avg_amount,

    COUNT_DISTINCT(transaction_id) as unique_transactions

FROM payment_events_stream
WINDOW TUMBLING (SIZE 5 MINUTES)
GROUP BY fi_id, payment_rail
EMIT CHANGES;

-- Table: Real-Time Success Rates
CREATE TABLE payment_success_rates_realtime AS
SELECT
    payment_type,
    payment_rail,
    WINDOWSTART as window_start,

    COUNT(*) as total_transactions,
    SUM(CASE WHEN status = 'SETTLED' THEN 1 ELSE 0 END) as successful_count,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) as failed_count,

    CAST(SUM(CASE WHEN status = 'SETTLED' THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*) * 100
        as success_rate_pct

FROM payment_events_stream
WINDOW TUMBLING (SIZE 15 MINUTES)
GROUP BY payment_type, payment_rail
EMIT CHANGES;

-- Table: Real-Time High-Value Transaction Alerts
CREATE TABLE high_value_alerts AS
SELECT
    transaction_id,
    payment_type,
    fi_id,
    amount,
    event_timestamp

FROM payment_events_stream
WHERE amount > 100000
EMIT CHANGES;

-- Stream: Enriched Payments (Join with FI Metadata)
CREATE STREAM enriched_payments AS
SELECT
    p.transaction_id,
    p.payment_type,
    p.amount,
    p.event_timestamp,

    fi.fi_name,
    fi.region,
    fi.asset_size_category

FROM payment_events_stream p
LEFT JOIN financial_institutions_table fi
    ON p.fi_id = fi.fi_id
EMIT CHANGES;
```

### Benefits
- **Zero Latency:** Aggregates update as events arrive (no batch delay)
- **Windowed Aggregations:** Track metrics over rolling time windows
- **Stream Joins:** Enrich payment data with reference data in real-time
- **Alerting:** Detect anomalies immediately

### Use Cases
- Real-time dashboards (live transaction counts, volumes)
- Operational monitoring (success rates, error rates)
- Instant alerting (high-value transactions, fraud patterns)

---

## Summary Comparison

| Schema Approach | Best For | Complexity | Query Performance | Real-Time Support |
|-----------------|----------|------------|-------------------|-------------------|
| **Star Schema** | BI/Analytics, Reporting | Medium | Very Fast (aggregations) | Batch (daily/hourly) |
| **Event Sourcing** | Audit trails, Temporal queries | High | Medium (reconstruction needed) | Real-time append |
| **Graph Database** | Network analysis, Fraud detection | High | Fast (path queries) | Real-time |
| **Columnar Store** | Big data analytics, Data warehouse | Medium | Very Fast (scans) | Near real-time |
| **Routing Intelligence** | Rail optimization, ML training | Medium | Fast (indexed queries) | Real-time |
| **Fraud Feature Store** | Real-time fraud scoring | High | Very Fast (pre-calculated) | Real-time |
| **Streaming Views** | Live dashboards, Monitoring | Very High | Instant (materialized) | Real-time |

---

## Hybrid Recommendation

For JHBI, I recommend a **hybrid approach**:

1. **Raw Zone:** Event sourcing (immutable CDC events)
2. **Silver Zone:** Star schema (normalized, conformed dimensions)
3. **Gold Zone:**
   - Columnar aggregates (for BI tools)
   - Graph database (for fraud/network analysis)
   - Feature store (for real-time ML)
4. **Streaming Layer:** Real-time materialized views for dashboards

This gives you:
- **Flexibility:** Multiple query patterns supported
- **Performance:** Optimized for each use case
- **Auditability:** Complete event history
- **Real-Time:** Streaming for monitoring
- **Analytics:** Star schema for BI tools

