# Unity Pod PR Template

## 📋 Summary
<!-- Brief description of the API/integration change -->

## 🎯 Jira Ticket
[JHBI-XXX](https://jira.company.com/browse/JHBI-XXX)

---

## 🔌 API Changes

- [ ] **No API changes** - Internal refactoring only
- [ ] **New endpoint** - No breaking changes
- [ ] **Modified endpoint** - Backward compatible
- [ ] **Breaking change** - Requires coordination

**Affected Endpoints:**
<!-- List all endpoints added/modified -->
- `GET /api/v1/payments` - Added tenant_id filter
- `POST /api/v1/payments/bulk` - New bulk endpoint

---

## 📜 API Contract

### OpenAPI/Swagger Spec

```yaml
openapi: 3.0.0
paths:
  /api/v1/payments:
    get:
      summary: Get filtered payments
      parameters:
        - name: tenant_id
          in: query
          required: true
          schema:
            type: string
          description: Financial institution tenant ID
        - name: start_date
          in: query
          required: false
          schema:
            type: string
            format: date
        - name: end_date
          in: query
          required: false
          schema:
            type: string
            format: date
      responses:
        200:
          description: Success
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
        400:
          description: Bad Request
        401:
          description: Unauthorized
        404:
          description: Not Found
        500:
          description: Internal Server Error
```

---

## 📥 Request/Response Examples

### Example Request
```bash
curl -X GET "https://api.jhbi.com/v1/payments?tenant_id=FI_12345&start_date=2026-02-01&end_date=2026-02-17" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"
```

### Example Response (Success)
```json
{
  "data": [
    {
      "transaction_id": "txn_abc123",
      "tenant_id": "FI_12345",
      "payment_type": "ACH",
      "amount": 100.00,
      "currency_code": "USD",
      "status": "SETTLED",
      "transaction_date": "2026-02-15",
      "created_timestamp": "2026-02-15T10:00:00Z"
    }
  ],
  "pagination": {
    "total": 1250,
    "page": 1,
    "per_page": 50,
    "pages": 25
  },
  "meta": {
    "request_id": "req_xyz789",
    "timestamp": "2026-02-17T10:00:00Z"
  }
}
```

### Example Response (Error)
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid tenant_id format",
    "details": {
      "field": "tenant_id",
      "expected": "FI_[0-9]{5}",
      "received": "invalid"
    },
    "request_id": "req_xyz789",
    "timestamp": "2026-02-17T10:00:00Z"
  }
}
```

---

## 🛡️ Error Handling

### HTTP Status Codes
| Code | Scenario | Response |
|------|----------|----------|
| 200 | Success | Data returned |
| 201 | Created | Resource created |
| 400 | Bad Request | Validation errors |
| 401 | Unauthorized | Invalid/missing token |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource doesn't exist |
| 429 | Rate Limit | Too many requests |
| 500 | Server Error | Internal error occurred |
| 503 | Service Unavailable | Dependency down |

### Error Response Format
All errors follow consistent format:
```typescript
interface ErrorResponse {
  error: {
    code: string;           // Machine-readable error code
    message: string;        // Human-readable message
    details?: object;       // Additional context
    request_id: string;     // For debugging
    timestamp: string;      // ISO 8601
  }
}
```

### Validation Rules
<!-- Document all validation rules -->
- `tenant_id`: Required, format `FI_[0-9]{5}`
- `start_date`: Optional, format `YYYY-MM-DD`, must be <= end_date
- `end_date`: Optional, format `YYYY-MM-DD`, max 90 days from start_date

---

## 🔗 Cross-Pod Impact

### Ingestion Pod
- [ ] **No impact**
- [ ] **Data model change required**
  - Description: <!-- what needs to change -->
  - Ingestion PR: [link]
  - Deployment sequence: Ingestion first, then Unity

### Portal Pod
- [ ] **No impact**
- [ ] **UI update required**
  - Description: <!-- what needs to change -->
  - Portal PR: [link]
  - Deployment sequence: Unity first, then Portal

### Coordination Required
- [ ] No coordinated deployment needed
- [ ] Coordinated deployment sequence:
  1. <!-- Step 1 -->
  2. <!-- Step 2 -->
  3. <!-- Step 3 -->

---

## ⚡ Performance

### Load Testing Results
- **Throughput:** X requests/second
- **Latency (p50):** X ms
- **Latency (p95):** Y ms
- **Latency (p99):** Z ms
- **Resource usage:** X% CPU, Y MB memory

**Load Test Details:**
- Simulated load: <!-- describe -->
- Test duration: <!-- duration -->
- Tool used: <!-- k6 / JMeter / etc. -->

### Database Impact
- [ ] No new queries
- [ ] New queries added - reviewed by DBA
- [ ] Query plan analyzed and optimized
- [ ] Indexes added: <!-- list -->

**Query Performance:**
```sql
-- Example query
EXPLAIN ANALYZE
SELECT * FROM unified_payment_transactions
WHERE tenant_id = 'FI_12345'
  AND transaction_date BETWEEN '2026-02-01' AND '2026-02-17';

-- Execution time: X ms
-- Rows scanned: Y
-- Index used: idx_tenant_date
```

### Caching Strategy
- [ ] No caching
- [ ] Redis caching implemented
  - Cache key pattern: `payments:{tenant_id}:{start_date}:{end_date}`
  - TTL: 5 minutes
  - Cache hit ratio target: > 70%

---

## 🔒 Security

### Authentication
- [ ] Requires valid JWT token
- [ ] Token validation implemented
- [ ] Permission checks added

### Authorization
- [ ] Row-level security enforced (tenant_id filtering)
- [ ] User can only access their tenant's data
- [ ] Admin role can access all tenants

### Data Protection
- [ ] No PII/PCI data in logs
- [ ] Sensitive fields masked in responses
- [ ] SQL injection prevention (parameterized queries)
- [ ] Input validation on all parameters

### Rate Limiting
- [ ] Rate limiting applied: <!-- X requests per minute -->
- [ ] Rate limit headers included in response
- [ ] Burst allowance: <!-- Y requests -->

---

## 🧪 Testing

### Unit Tests
- [ ] All new functions have unit tests
- [ ] Edge cases covered
- [ ] Error paths tested
- [ ] Test coverage: X%

### Integration Tests
- [ ] API endpoint integration tests added
- [ ] Database integration tested
- [ ] External service mocks implemented
- [ ] Happy path tested
- [ ] Error scenarios tested

### End-to-End Tests
- [ ] E2E test added for new flow
- [ ] Tested in staging environment
- [ ] Verified with Portal team (if applicable)

**Key Test Cases:**
1. <!-- Test case 1 -->
2. <!-- Test case 2 -->
3. <!-- Test case 3 -->

---

## 🔄 Backward Compatibility

- [ ] **Fully backward compatible**
  - Existing clients continue to work without changes
  - New fields are optional/have defaults

- [ ] **Versioned API (v1 → v2)**
  - Old version: `/api/v1/payments`
  - New version: `/api/v2/payments`
  - v1 deprecation date: <!-- date -->

- [ ] **Breaking change**
  - Migration guide: <!-- link or describe -->
  - Affected clients: <!-- list -->
  - Coordination plan: <!-- describe -->

---

## 🚀 Deployment

### Environment Variables
```bash
# New or modified environment variables
DATABASE_CONNECTION_POOL_SIZE=20
REDIS_CACHE_TTL_SECONDS=300
RATE_LIMIT_REQUESTS_PER_MINUTE=100
```

### Database Migrations
- [ ] No migrations needed
- [ ] Migration script: `migrations/YYYYMMDD_description.sql`
- [ ] Rollback script: `migrations/YYYYMMDD_description_rollback.sql`
- [ ] Migration tested in staging

### Deployment Steps
1. Run database migration (if applicable)
2. Deploy Unity service (blue-green deployment)
3. Monitor error rates for 30 minutes
4. If stable, complete deployment
5. If issues, rollback

### Health Checks
- [ ] `/health` endpoint returns 200
- [ ] Database connectivity verified
- [ ] Redis connectivity verified (if applicable)
- [ ] Dependent services reachable

---

## ⚠️ Breaking Changes

- [ ] **No breaking changes**
- [ ] **Breaking changes:**
  - <!-- Describe what breaks -->
  - **Affected consumers:** Portal, external clients
  - **Migration path:** <!-- How to adapt -->
  - **Timeline:** <!-- When will old version be deprecated? -->

---

## 🔄 Rollback Plan

**If deployment fails or causes issues:**

1. **Immediate action:** Revert deployment
   ```bash
   kubectl rollout undo deployment/unity-api
   ```

2. **Database rollback (if migration ran):**
   ```bash
   psql -f migrations/YYYYMMDD_description_rollback.sql
   ```

3. **Communication:**
   - Post in #engineering-unity
   - Notify Portal and Ingestion teams if coordinated deployment
   - Create incident ticket

4. **Verification:**
   - Verify old version is healthy
   - Check dependent services still working
   - Monitor error rates

**Risk Level:** 🟢 Low / 🟡 Medium / 🔴 High

---

## 📊 Monitoring & Alerts

### Metrics to Monitor
- API response time (< 200ms p95)
- Error rate (< 1%)
- Request volume
- Cache hit ratio (> 70%)
- Database query performance

### Alerts Configured
- [ ] High error rate alert (> 5% for 5 minutes)
- [ ] High latency alert (> 500ms p95)
- [ ] Database connection pool exhaustion
- [ ] Rate limit exceeded frequently

**Dashboard:** [Link to Grafana/DataDog dashboard]

---

## 📝 Documentation Updates

- [ ] API documentation updated (Swagger/OpenAPI)
- [ ] README updated
- [ ] Architecture diagram updated (if applicable)
- [ ] Runbook updated with new failure modes
- [ ] Postman collection updated

---

## ✅ Checklist

- [ ] Self-reviewed the diff
- [ ] API contract documented
- [ ] Request/response examples provided
- [ ] Error handling comprehensive
- [ ] Security reviewed (auth, validation, sanitization)
- [ ] Performance tested under load
- [ ] Database queries optimized
- [ ] Unit and integration tests passing
- [ ] Cross-pod impact assessed
- [ ] Backward compatibility verified
- [ ] Monitoring and alerts configured
- [ ] Documentation updated
- [ ] All CI/CD checks passing

---

## 🔍 Review Focus Areas

**Please pay special attention to:**
<!-- Guide reviewers on what to focus on -->
- SQL query optimization (services/payment_service.py, lines 89-120)
- Error handling for edge cases (controllers/payment_controller.py)
- Rate limiting logic (middleware/rate_limiter.py)

---

## 📞 Questions or Concerns?

**Slack:** #unity-team or tag @unity-lead

**Related Documentation:**
- [API Standards](link)
- [Security Guidelines](link)
- [Performance SLOs](link)
