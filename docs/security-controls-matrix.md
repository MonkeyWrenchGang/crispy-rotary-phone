# PCI Security Controls Matrix

| Control Area | Requirement | Implementation | Evidence Artifact |
| --- | --- | --- | --- |
| Key management | Strong cryptographic key lifecycle and separation of duties | Cloud KMS key ring with HSM-backed keys, 90-day rotation, IAM least privilege for key usage | KMS key metadata export, IAM policy snapshots, rotation run logs |
| Data encryption at rest | PAN data must be encrypted | Envelope encryption pattern for PAN payloads before storage in vault tables | Encryption design doc, integration test evidence, schema review |
| Data encryption in transit | Encrypt all traffic carrying CHD | TLS 1.2+ for ingress, internal service traffic over private networking | TLS config output, API gateway settings, penetration test report |
| Access control | Restrict access by role/service identity | Workload identity + service identity header checks for domain/purpose and detokenize permission | IAM role matrix, authz policy tests, access review records |
| Authentication | Strong service authN | Internal OAuth/JWT or mTLS-bound service identity assertions | Auth config baseline, token verification tests |
| Audit logging | Record all access to CHD/token operations | Immutable audit event stream to Pub/Sub and warehouse sink; include request id, actor, action, outcome | Audit samples, retention config, SIEM dashboard export |
| Log redaction | Prevent PAN/CVV in logs | Structured logging middleware with denylist redaction and payload validation | Log policy config, redaction unit tests, sample sanitized logs |
| Data retention | Defined retention and secure disposal | Time-bound retention for audit and token state, automated lifecycle rules | Retention policy docs, storage lifecycle settings |
| Secure SDLC | Vulnerability and code quality controls | CI pipeline with SAST/dependency scans, policy checks, test gates | Pipeline configuration, scan reports, release approvals |
| Incident response | Detect and respond to security events | Alerting for authz failures, unusual de-tokenize spikes, and key access anomalies | Incident runbook, drill records, postmortem templates |
| Change management | Controlled production change process | Canary deployment with rollback thresholds and approval workflow | Release checklist, deployment logs, rollback exercise evidence |
| Business continuity | Recover within RTO/RPO objectives | Backup/export strategy for vault metadata and replayable audit streams | Recovery test report, backup schedules, restore validation |

## Evidence Collection Checklist

- Monthly IAM access review records.
- Quarterly key rotation drill and attestation.
- Continuous audit pipeline health dashboard.
- Redaction compliance checks against sampled logs.
- Incident simulations for detokenize abuse and key compromise.
- SDLC evidence bundle for each release candidate.
