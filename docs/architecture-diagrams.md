# Architecture And Event Sequence Diagrams

## System Fit Diagram

```mermaid
flowchart LR
  subgraph clients [ClientsAndConsumers]
    clientApps[ClientApps]
  end

  subgraph edge [IngressAndAPI]
    apiGateway[API_Gateway]
    tokenApi[TokenizationAPI_CloudRun]
  end

  subgraph policy [IdentityAndPolicy]
    authPolicy[AuthZ_PolicyChecks]
  end

  subgraph data [VaultAndDataPlane]
    redisCache[Redis_HotCache]
    spannerVault[Spanner_TokenVault]
    kmsKeys[CloudKMS_HSMKeys]
    secretManager[SecretManager]
  end

  subgraph observability [AuditAndObservability]
    pubsubAudit[PubSub_AuditEvents]
    bigqueryAudit[BigQuery_AuditStore]
    monitoring[CloudMonitoring_Alerts]
  end

  clientApps --> apiGateway
  apiGateway --> tokenApi
  tokenApi --> authPolicy
  tokenApi --> redisCache
  tokenApi --> spannerVault
  tokenApi --> kmsKeys
  tokenApi --> secretManager
  tokenApi --> pubsubAudit
  pubsubAudit --> bigqueryAudit
  tokenApi --> monitoring
```

## Tokenize / Detokenize Sequence

```mermaid
sequenceDiagram
  participant Client as ClientService
  participant Gateway as API_Gateway
  participant API as TokenizationAPI
  participant Policy as AuthZ_Policy
  participant Redis as Redis_Cache
  participant Spanner as Spanner_Vault
  participant KMS as CloudKMS
  participant Audit as PubSub_Audit

  rect rgb(245,245,245)
    Note over Client,Audit: TokenizeFlow
    Client->>Gateway: POST /v1/tokenize
    Gateway->>API: ForwardRequest
    API->>Policy: ValidateIdentity_Domain_Purpose
    Policy-->>API: AllowOrDeny
    API->>Redis: LookupReusableToken_ByFingerprint
    alt reusable token hit
      Redis-->>API: ActiveToken
      API->>Audit: PublishTokenizeEvent_Reuse
      API-->>Gateway: 200 TokenResponse
      Gateway-->>Client: 200 TokenResponse
    else miss or one-time mode
      Redis-->>API: Miss
      API->>KMS: EncryptPAN_EnvelopeKey
      KMS-->>API: CiphertextMaterial
      API->>Spanner: UpsertCardAndCreateToken
      Spanner-->>API: TokenRecord
      API->>Redis: WriteThroughCache
      API->>Audit: PublishTokenizeEvent_Create
      API-->>Gateway: 200 TokenResponse
      Gateway-->>Client: 200 TokenResponse
    end
  end

  rect rgb(245,245,245)
    Note over Client,Audit: DetokenizeFlow
    Client->>Gateway: POST /v1/detokenize
    Gateway->>API: ForwardRequest
    API->>Policy: ValidateDetokenizePermission
    Policy-->>API: AllowOrDeny
    API->>Redis: LookupTokenToCard
    alt cache hit
      Redis-->>API: CardReference
    else cache miss
      Redis-->>API: Miss
      API->>Spanner: ReadTokenAndCard
      Spanner-->>API: VaultRecord
      API->>Redis: PopulateHotCache
    end
    API->>KMS: DecryptPAN
    KMS-->>API: PAN
    API->>Audit: PublishDetokenizeEvent
    API-->>Gateway: 200 PANResponse
    Gateway-->>Client: 200 PANResponse
  end
```

## Failure And Control Notes

- De-tokenize fails closed when policy checks fail.
- Cache can be bypassed during partial outages; authorization cannot be bypassed.
- All tokenization/de-tokenization attempts publish audit events for compliance evidence.
