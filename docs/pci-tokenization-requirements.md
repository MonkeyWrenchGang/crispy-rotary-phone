# PCI Tokenization Service Requirements (Scale)

## 1. Purpose

Define requirements for a high-volume, low-latency PCI tokenization platform on GCP with Python services, including:
- token vault storage for sensitive card data
- multiple tokens per card by domain and purpose
- controlled de-tokenization for authorized services

This document is intended as the baseline for architecture, implementation, security controls, and production readiness. It aligns with [Google Cloud’s architecture guide for tokenizing sensitive cardholder data for PCI DSS](https://docs.cloud.google.com/architecture/tokenizing-sensitive-cardholder-data-for-pci-dss) and the [PCI DSS Tokenization Guidelines](https://www.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement_v2_0.pdf).

## 2. Scope

### In Scope

- Tokenization API for PAN to token conversion.
- De-tokenization API for token to PAN retrieval with strict authorization.
- Token revocation API.
- Vault data model and cryptographic key lifecycle controls.
- Audit logging and compliance evidence generation.
- Single-region high availability deployment.
- Load/performance validation up to 50k TPS class.

### Out Of Scope

- Direct cardholder-facing UI.
- Payment gateway orchestration.
- Multi-region active-active disaster architecture (future phase).

## 3. Stakeholders

- Payments Platform Engineering
- Security Engineering
- Compliance / GRC
- Site Reliability Engineering
- Tenant Integrations / Internal API Consumers

## 4. Definitions

- **PAN**: Primary Account Number.
- **CHD**: Cardholder Data (card data that PCI DSS Part 3 requires to be protected).
- **CDE**: Cardholder Data Environment; systems that process, store, or transmit CHD.
- **Token**: A surrogate value substituted for sensitive data (e.g., PAN). A token is meaningful only as a lookup key in a specific context. Per PCI tokenization guidance and GCP architecture: tokens must not contain user-specific information and must not be directly decryptable, so that loss of tokens does not compromise cardholder data.
- **Domain**: Namespace for token scoping (merchant/app/channel).
- **Purpose**: Allowed business function (payment, refund, etc.).
- **Reusable Token**: Stable token for same `(tenant, domain, purpose, PAN fingerprint)`.
- **One-Time Token**: Ephemeral token minted on each request.

## 5. Functional Requirements

### FR-01 Tokenize API

- System shall provide `POST /v1/tokenize`.
- Input shall include `tenant_id`, `domain`, `token_purpose`, `token_mode`, PAN payload, and `idempotency_key`.
- System shall support:
  - `REUSABLE` mode: return existing active token for matching scope when available.
  - `ONE_TIME` mode: always mint a new token.
- System shall return token metadata including state and optional expiry.

### FR-02 Multi-Token Per Card

- System shall support multiple tokens for one PAN across:
  - different domains
  - different purposes
  - one-time issuance
- System shall prevent token collisions globally.

### FR-02a Token Security (PCI / GCP Alignment)

- Tokens shall not contain any user-specific or cardholder-identifying information.
- Tokens shall not be directly decryptable to recover PAN without access to the secured vault and authorized de-tokenization path.
- Design shall ensure that compromise or loss of tokens alone cannot be used to derive or access cardholder data.

### FR-03 De-Tokenize API

- System shall provide `POST /v1/detokenize`.
- System shall require caller identity and policy checks before PAN release.
- System shall fail closed on authorization uncertainty or policy service errors.

### FR-04 Token Revocation

- System shall provide `POST /v1/tokens/revoke`.
- System shall support revocation by:
  - explicit token
  - `(tenant, domain, pan_fingerprint)` selector.
- Revoked tokens shall not be de-tokenizable.

### FR-05 Idempotency

- Tokenize requests shall be idempotent by `(tenant_id, idempotency_key)`.
- Replays with same key shall return original successful result.

### FR-06 Auditability

- Every tokenize, detokenize, revoke, and denied request shall emit an audit event.
- Audit events shall include request id, actor, action, outcome, and timestamp.

## 6. Data Requirements

### DR-01 Vault Data Model

- Vault shall maintain card records and token records with logical linkage.
- PAN shall never be stored plaintext.
- PAN fingerprint shall be deterministic per tenant for indexed lookup.

### DR-02 Data Retention

- Audit retention periods shall meet PCI and enterprise policy.
- Token and card metadata retention shall align with contractual and legal obligations.

### DR-03 Data Residency

- Data shall remain in configured single region (initial phase).

## 7. Security And PCI Requirements

### SR-01 Encryption

- CHD shall be encrypted in transit (TLS 1.2+).
- CHD shall be encrypted at rest using envelope encryption.
- KEKs shall be managed in Cloud KMS; production should use HSM-backed protection where required. Cloud KMS shall host encryption keys and perform encrypt/decrypt of stored account data; keys shall be rotated regularly per SR-03.

### SR-02 Access Control

- Access shall be least-privilege and identity-based. A dedicated service account shall be used for the tokenization service (not the default Cloud Run/Compute Engine service account); it shall have only the roles necessary (e.g., Cloud KMS CryptoKey Encrypter/Decrypter) to operate the tokenizer and detokenizer.
- All API access shall require authenticated caller identity (e.g., OAuth2/identity token); unauthenticated access shall be disabled (`no-allow-unauthenticated` / equivalent). Callers must hold invoke permission (e.g., Cloud Run Invoker or equivalent) to call tokenize/detokenize.
- De-tokenization shall require explicit permission by service + domain + purpose.
- Administrative break-glass access shall require dual control.

### SR-02a Network And CDE (PCI DSS 1.2, 1.3)

- In a PCI DSS compliant CDE, inbound and outbound traffic shall be limited to authorized connections. PCI DSS requirements 1.2 and 1.3 require tight controls on network traffic.
- Serverless runtimes (e.g., Cloud Run, App Engine) do not offer a two-way configurable firewall. Therefore the organization shall either:
  - implement and document compensating controls at the application and gateway layer, and obtain QSA/SAQ acceptance; or
  - deploy the tokenization service on a platform with full VPC controls (e.g., GKE, Compute Engine managed instance groups) for production CDE.
- Documented architecture and control set shall be acceptable to the Qualified Security Assessor or Self-Assessment Questionnaire process.

### SR-03 Key Management

- Keys shall have defined rotation cadence (target 90 days); Cloud KMS rotation period shall be configured accordingly.
- Key usage shall be logged and monitored for anomaly detection.

### SR-04 Logging And Redaction

- PAN/CVV shall never be present in logs, traces, or error bodies.
- Structured logging shall enforce sensitive field redaction.

### SR-05 PCI Evidence

- System shall produce artifacts for audits:
  - access review records
  - key rotation logs
  - security test evidence
  - incident and change records

### SR-06 Dependencies And Supply Chain (GCP Production Guidance)

- Dependencies (e.g., Python packages) shall be pinned to specific, vetted versions. Versions shall be bundled with the application or sourced from a private, trusted repository.
- This approach reduces risk of downtime from public repository outages and from supply-chain attacks on packages assumed to be safe. Pre-built, bundled deployments are preferred to reduce deployment time and improve launch/scaling consistency.

## 8. Performance And Scale Requirements

### NFR-01 Throughput

- Platform shall support peak 50,000 RPS aggregate class.
- Platform shall tolerate short bursts above baseline without data loss.

### NFR-02 Latency (Service Side)

- Tokenize: p95 <= 30ms, p99 <= 60ms.
- De-tokenize: p95 <= 35ms, p99 <= 70ms.
- Revoke: p95 <= 50ms, p99 <= 120ms.

### NFR-03 Error Rate

- Under normal peak load, request failure rate shall remain below 1%.

### NFR-04 Concurrency And Fairness

- Platform shall support high concurrent client connections.
- Per-tenant and per-domain rate controls shall prevent noisy-neighbor impact.

## 9. Reliability Requirements

### RR-01 Availability

- Tokenize and detokenize APIs shall target 99.95% monthly availability.

### RR-02 Graceful Degradation

- Cache failures shall degrade to persistent store path.
- Authorization failures shall never degrade to allow-path.

### RR-03 Recovery

- RTO and RPO targets shall be defined and validated via drills.

## 10. Operational Requirements

### OR-01 Observability

- Metrics, logs, and traces shall be correlated by request id.
- Dashboards shall provide endpoint, tenant, and dependency health views.

### OR-02 Alerting

- Alerts shall cover:
  - SLO burn rate
  - latency and error spikes
  - authz anomalies
  - key access anomalies
  - dependency saturation

### OR-03 Release Safety

- Canary rollout with progressive traffic shifts shall be required.
- Automated rollback triggers shall be configured for latency/error/security violations.

### OR-04 Incident Readiness

- Runbooks shall exist for latency, authorization, and crypto incidents.
- Scheduled game days shall validate response procedures.

## 11. API Contract Requirements

- APIs shall be versioned under `/v1`.
- Request/response schemas shall be formally published in OpenAPI.
- Error model shall be uniform with machine-readable error codes.

## 12. Test And Validation Requirements

### TV-01 Functional Validation

- Unit and integration tests shall cover:
  - reusable vs one-time behavior
  - idempotency behavior
  - revocation effects
  - authorization denial paths

### TV-02 Performance Validation

- Staged load tests at 10k, 25k, and 50k profiles shall be executed.
- Validation shall include mixed workload proportions for tokenize/detokenize/revoke.

### TV-03 Security Validation

- Threat model (STRIDE or equivalent) shall be completed and tracked.
- Authz bypass and key misuse simulations shall be executed.

## 13. Compliance And Governance Requirements

- Controls shall map to PCI DSS requirements and internal policies.
- Evidence repository shall be maintained per release.
- Change approvals and exception handling shall be auditable.

## 14. Acceptance Criteria

Service is accepted for production when all are true:
- All functional requirements FR-01 to FR-06 and FR-02a are implemented and tested.
- PCI/security requirements SR-01 to SR-06 are implemented with evidence.
- Network/CDE controls (SR-02a) are satisfied either by compensating controls (documented and accepted) or by deployment on a platform with full VPC controls.
- Load tests demonstrate compliance with NFR targets in staging.
- Alerting, runbooks, and rollout controls are validated through drills.
- Compliance and security stakeholders sign off release readiness.

## 15. Risks And Assumptions

- Assumes trusted internal network controls and service identity issuance are in place.
- 50k TPS achievement depends on production-grade scaling and distributed load generation.
- Single-region design minimizes complexity but increases regional dependency risk.
- Use of serverless (Cloud Run) for CDE may require explicit compensating controls and QSA/SAQ acceptance; GKE or Compute Engine with VPC controls may be preferred for production PCI scope.

## 16. References

- [Tokenizing sensitive cardholder data for PCI DSS \| Google Cloud Architecture Center](https://docs.cloud.google.com/architecture/tokenizing-sensitive-cardholder-data-for-pci-dss) — GCP sample deployment using Cloud Run, Cloud KMS, and IAM; production considerations for network controls and dependency management.
- [PCI Data Security Standard (DSS)](https://www.pcisecuritystandards.org/document_library) — Baseline compliance framework.
- [PCI DSS Tokenization Guidelines Information Supplement](https://www.pcisecuritystandards.org/documents/Tokenization_Guidelines_Info_Supplement_v2_0.pdf) — Token properties and vault requirements.
