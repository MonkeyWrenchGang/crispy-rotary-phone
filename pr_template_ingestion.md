# Ingestion Pod PR Template

## 📋 Summary
<!-- Brief description of the data pipeline/schema change -->

## 🎯 Jira Ticket
[JHBI-XXX](https://jira.company.com/browse/JHBI-XXX)

---

## 📊 Data Source Information

**Source System:** <!-- iPay / PayCenter / Payrailz / EPS / CPS / Wires / Tap2Local / BPS -->

**Payment Type:** <!-- ACH / Wire / Card / Zelle / RTP / FedNow / Check / Bill Pay / etc. -->

**Data Volume:** <!-- Expected records per day -->

---

## 🔨 Changes Made

### Schema Changes
- [ ] No schema changes
- [ ] New table created
- [ ] Columns added to existing table
- [ ] Columns modified
- [ ] Columns dropped

**Tables Affected:**
<!-- List tables and specific changes -->

### Migration Scripts
- [ ] DDL migration script: `migrations/YYYYMMDD_description.sql`
- [ ] Rollback script: `migrations/YYYYMMDD_description_rollback.sql`
- [ ] Data backfill script (if needed): `scripts/backfill_xxx.py`

### Code Changes
- [ ] CDC ingestion logic
- [ ] Data validation rules
- [ ] Transformation logic
- [ ] Error handling

---

## 📥 Sample Data

### Input (Source System)
```json
{
  "transaction_id": "ABC123",
  "amount": 100.00,
  "timestamp": "2026-02-17T10:00:00Z"
}
```

### Output (Raw Layer)
```json
{
  "source_transaction_id": "ABC123",
  "amount": 100.00,
  "_cdc_timestamp": "2026-02-17T10:00:00Z",
  "_cdc_sequence_id": "12345",
  "_tenant_id": "FI_12345"
}
```

---

## ⚡ Performance Metrics

### Throughput
- **Before:** X records/sec
- **After:** Y records/sec
- **Impact:** +/- Z%

### Latency
- **Before:** X minutes from source to raw
- **After:** Y minutes from source to raw

### Resource Usage
- **Memory:** X MB → Y MB
- **CPU:** X% → Y%

---

## 🧪 Testing

### Data Quality
- [ ] Tested with sample data (100 records)
- [ ] Tested with large dataset (1M+ records)
- [ ] Validated all required fields populated
- [ ] Verified CDC metadata correctness
- [ ] Tested error handling for malformed data

### Edge Cases
- [ ] Null/missing values handled
- [ ] Duplicate records handled (idempotency)
- [ ] Out-of-order data handled
- [ ] Schema evolution tested (if applicable)

### Integration
- [ ] Verified silver layer transformations work
- [ ] Checked downstream gold layer aggregations
- [ ] Tested end-to-end: source → raw → silver → gold

---

## 🔗 Downstream Impact

### Silver Layer
- [ ] No changes needed
- [ ] Silver layer transformations updated: [PR link]
- [ ] New fields added to unified schema

### Gold Layer
- [ ] No changes needed
- [ ] Aggregations updated: [PR link]

### API Layer (Unity)
- [ ] No impact
- [ ] Unity team notified of data model change
- [ ] API contract updated: [PR link]

### Portal Team
- [ ] No impact
- [ ] Portal team notified: [link to Slack thread]

---

## ⚠️ Breaking Changes

- [ ] **No breaking changes**
- [ ] **Schema change** - Coordinated with downstream teams
- [ ] **Data contract change** - Migration plan: <!-- describe -->

**Deployment Sequence:**
<!-- If coordinated deployment needed -->
1. Merge this PR (Ingestion)
2. Wait for X hours/data to backfill
3. Merge Unity PR
4. Merge Portal PR

---

## 🚀 Deployment Plan

### Pre-Deployment
- [ ] Run migration script in dev environment
- [ ] Verify data quality in dev
- [ ] Create rollback script

### Deployment
- [ ] Run migration: `psql -f migrations/YYYYMMDD_description.sql`
- [ ] Monitor ingestion logs for 30 minutes
- [ ] Verify record counts match expectations
- [ ] Check error rates in CloudWatch/DataDog

### Post-Deployment
- [ ] Verify silver layer updates correctly
- [ ] Monitor for 24 hours
- [ ] Update documentation

### Rollback Procedure
```bash
# If issues arise, rollback with:
psql -f migrations/YYYYMMDD_description_rollback.sql

# Then redeploy previous version:
git revert <commit-hash>
kubectl rollout undo deployment/ingestion-service
```

---

## 📝 Documentation Updates

- [ ] README updated
- [ ] Schema documentation updated: `docs/SCHEMA_DOCUMENTATION.md`
- [ ] Data catalog updated: `JHBI_Data_Catalog.xlsx`
- [ ] Runbook updated (if new failure modes)

---

## ✅ Checklist

- [ ] Self-reviewed the diff
- [ ] Tested with realistic data volumes
- [ ] CDC metadata fields populated correctly
- [ ] Idempotency verified (can re-run safely)
- [ ] Error handling includes logging and alerts
- [ ] No PII/PCI data in logs
- [ ] Monitoring/alerting configured
- [ ] All CI/CD checks passing

---

## 🔍 Review Focus Areas

**Please pay special attention to:**
<!-- Guide reviewers on what to focus on -->
- Data validation logic (lines X-Y)
- CDC sequence handling (lines A-B)
- Error handling for [specific scenario]

---

## 📞 Questions or Concerns?

**Slack:** #ingestion-team or tag @ingestion-lead

**Related Documentation:**
- [JHBI Schema Docs](link)
- [CDC Standards](link)
- [Data Quality Guidelines](link)
