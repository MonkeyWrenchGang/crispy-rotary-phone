# API Contract

Base path: `/v1`

Authentication:
- Internal service-to-service identity via `x-service-identity` header.
- Caller must be authorized for the target `domain`.
- De-tokenization additionally requires explicit detokenize permission.

Observability:
- Optional `x-request-id` accepted and echoed.
- If not provided, service generates one.

## `POST /v1/tokenize`

Create a domain-scoped token for a PAN.

### Request

```json
{
  "tenant_id": "tenant-a",
  "domain": "checkout",
  "token_purpose": "payment",
  "token_mode": "REUSABLE",
  "pan": "4111111111111111",
  "exp_month": 12,
  "exp_year": 2030,
  "ttl_seconds": 3600,
  "idempotency_key": "8+ char unique key"
}
```

### Response 200

```json
{
  "token": "5R2eW...s8p",
  "token_mode": "REUSABLE",
  "token_state": "ACTIVE",
  "expires_at": "2026-02-17T12:30:00Z",
  "reused_existing": true,
  "request_id": "9bc7..."
}
```

### Idempotency Behavior

- Idempotency scope: `(tenant_id, idempotency_key)`.
- Repeated requests with same idempotency key return original tokenization result.
- REUSABLE mode may also return previously generated active token by `(tenant_id, domain, pan_fingerprint, token_purpose)`.

## `POST /v1/detokenize`

Resolve a token to PAN for authorized callers only.

### Request

```json
{
  "tenant_id": "tenant-a",
  "domain": "checkout",
  "purpose": "payment",
  "token": "5R2eW...s8p"
}
```

### Response 200

```json
{
  "token": "5R2eW...s8p",
  "pan": "0000000000001111",
  "exp_month": 12,
  "exp_year": 2030,
  "request_id": "9bc7..."
}
```

## `POST /v1/tokens/revoke`

Revoke active tokens by token id or by PAN fingerprint selector.

### Request by token

```json
{
  "tenant_id": "tenant-a",
  "domain": "checkout",
  "token": "5R2eW...s8p",
  "reason": "merchant_request"
}
```

### Request by fingerprint

```json
{
  "tenant_id": "tenant-a",
  "domain": "checkout",
  "pan_fingerprint": "abc123...",
  "reason": "fraud_signal"
}
```

### Response 200

```json
{
  "revoked_count": 2,
  "request_id": "9bc7..."
}
```

## Errors

Uniform error body:

```json
{
  "error_code": "FORBIDDEN",
  "message": "domain not allowed for service identity",
  "request_id": "9bc7..."
}
```

Status mapping:
- `400` `INVALID_REQUEST`
- `401` `UNAUTHORIZED`
- `403` `FORBIDDEN`
- `404` `TOKEN_NOT_FOUND`
- `409` `CONFLICT`
- `500` `INTERNAL_ERROR`
