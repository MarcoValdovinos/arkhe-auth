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

## REALIDAD AUDITADA 15-Dic-2026 (Fase 5, no borrar lo anterior sin APRUEBO)
- Real: GET /health, GET /v1/keys (ML-DSA-87 pub), POST /v1/sign (max 50MB), POST /v1/verify, /v1/guard/* en api/guardian.py. NO existe POST/GET /v1/audit.
- Real: ledger en sentinels_ledger.jsonl (flock+fsync+hash chain), NO PostgreSQL.
- Real: core/signage en core/signer/signerr + core/verifier/verifier, arkhe_auth/arkhe_invariants.py solo def resolve(ark).
- Real: kronos/ monorepo pnpm, contracts/AnchorLog.sol, docs/03-arquitectura, 05-gobernanza.
- Real: evidencia en docs/evidencia-solfeggio/ bloques-minado-1/2/3, ARKHE-0001-PQC, ARKHE-0002-PQC, sellar.py, evidencia-pacto.json.
- PQC mapeo: API ML-DSA-87, evidencia PQC ML-DSA-65 (1952 pub / 3309 sig), satoshi-sentinel.md 1312/2420 = ML-DSA-44 SUPOSICION en conflicto. Documentar cual va donde.
- F5-3: CORS allow_origins=["*"] en api/main.py, restringir en produccion.
- F5-4: GET / definido 3 veces en api/main.py, limpiar duplicado.
- Llaves: privadas arkhe-key*.pem NO en git, solo arkhe-key.pub tracked, .gitignore las cubre.

## Esquema receipt versionado PROPUESTO (no implementado, no romper compat)
```json
{"schema_version": "arkhe-receipt-v1", "file_hash_sha256": "...", "algorithm": "ML-DSA-87", "signature_b64": "...", "public_key_b64": "...", "timestamp_utc": "...", "metadata": {"author": "...", "origin": "Humano", "ai_tool": "Ninguna"}, "previous_hash": null}

Kronos receipt propuesto: {"schema_version": "kronos-receipt-v1", "pactoHash": "...", "txHash": "...", "block": 0, "chainId": 84532, "contract": "0x9B2CB3c8762A6a5AE14df6a50F617984892795d5", "huellaHash": "...", "firmaPQCHash": "...", "uriEvidencia": "..."}
