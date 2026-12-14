# Architecture

## Components

AI Agent -> ARKHE API -> Hash Chain -> PostgreSQL

## External Interface

### CLI
```
arkhe audit --agent-id <id>
arkhe verify --chain-id <id>
arkhe sign --file <path>
```

### HTTP API

POST /v1/audit -> {record_id, hash, signature}
GET /v1/audit/:id -> {record, previous_hash, verified}
POST /v1/verify -> {valid, first_broken}
POST /v1/sign -> {signature, algorithm: ML-DSA-87}

## Cryptographic Stack

- Hashing: SHA-256
- Signing: Ed25519 + ML-DSA-87
- KEM: ML-KEM-768
- Timestamp: OpenTimestamps
