# Arkhe Receipt Protocol, Version 1 (ARP-1)

**Document**: draft-valdovinos-arkhe-receipt-00
**Status**: Draft (pre-IETF)
**Version**: 1.0.0
**Date**: 2026-12-31
**Author**: Marco Antonio Rojas Valdovinos
**Contact**: marco.a.rojas.v@hotmail.com
**Reference impl**: https://github.com/MarcoValdovinos/arkhe-auth
**License**: CC BY 4.0 (spec) / MIT (code)

## Abstract

ARP-1 defines a cryptographic protocol for portable, offline-verifiable
receipts of actions performed by autonomous agents. A receipt states:
*this key signed this action, on this data, at this time, as step N of
this chain.* Receipts can be bundled, witnessed, and anchored to public
channels (GitHub, Bitcoin) with no centralized party for verification.

## Status of This Memo

This is a draft specification. It is not yet an IETF RFC. Implementations
SHOULD validate against specs/test-vectors/. Feedback via GitHub issues.

## 1. Introduction

### 1.1 Problem

AI agent frameworks lack a standard for proving what an agent did.
Existing logs (LangChain callback logs, AutoGen transcripts, CrewAI
memory) are mutable, non-portable, and not externally timestamped.

### 1.2 Scope

ARP-1 specifies:
- Wire format for receipts, witnesses, bundles, chains
- Canonicalization and hash computation
- Signature scheme (Ed25519 required, ML-DSA-87 optional)
- Verification algorithms (deterministic, offline-capable)
- Optional anchoring to public channels

ARP-1 does NOT specify:
- Proof that an action occurred (only that a key claimed it)
- Proof that a key is bound to a human identity
- Prevention of collusion among signers
- Prevention of key theft

### 1.3 Prior Art

| Protocol | Relation |
|---|---|
| RFC 6962 (CT) | Merkle log; ARP-1 uses linear chains |
| RFC 7515 (JWS) | Signed JSON; ARP-1 simpler, agent-specific |
| RFC 8785 (JCS) | Canonical JSON; ARP-1 compatible |
| RFC 8032 (Ed25519) | Default signature algorithm |
| NIST FIPS 204 (ML-DSA) | Optional post-quantum signature |
| Sigstore | Witness model |
| OpenTimestamps | Bitcoin anchor (optional) |

## 2. Conventions

### 2.1 Requirements Language

MUST, MUST NOT, REQUIRED, SHALL, SHOULD, SHOULD NOT, MAY per RFC 2119.

### 2.2 Terminology

- Actor: agent or human identified by an Ed25519 public key
- Action: verb describing what happened
- Receipt: signed record of one action
- Witness: independent signature over a receipt id
- Bundle: receipt + witnesses + anchors, self-contained
- Chain: ordered list of bundles + links for a multi-step workflow
- Anchor: external immutable reference (GitHub, Bitcoin)

## 3. Data Model

### 3.1 Receipt

    {
      "v": 1,
      "actor": "claude-code@mymachine",
      "actor_key_id": "ab12cd34ef567890",
      "action": "deploy",
      "at": "2026-12-31T12:00:00Z",
      "data": { "target": "production", "sha": "abc123" },
      "previous_receipt": "<sha256-hex>|null",
      "id": "<sha256-hex>",
      "signature_ed25519": "<base64>",
      "signature_ml_dsa_87": "<base64>|"
    }

Signed fields: v, actor, actor_key_id, action, at, data, previous_receipt.
Unsigned: id, signature_ed25519, signature_ml_dsa_87.

### 3.2 Witness

    {
      "v": 1,
      "witness_id": "acme-compliance",
      "witness_key_id": "fedcba9876543210",
      "receipt_id": "<sha256-hex>",
      "witnessed_at": "2026-12-31T12:01:00Z",
      "note": "witnessed by acme",
      "signature": "<base64>",
      "witness_pubkey_pem": "-----BEGIN PUBLIC KEY-----..."
    }

### 3.3 Bundle

    {
      "v": 1,
      "schema": "arkhe-bundle/v1",
      "created_at": "...",
      "receipt": { /* Receipt */ },
      "actor_pubkey_pem": "...",
      "witnesses": [ /* Witness */ ],
      "anchors": [ { "kind": "github", "commit_sha": "...", "commit_url": "...", "anchored_at": "..." } ],
      "bundle_id": "<sha256-hex>"
    }

### 3.4 Chain

    {
      "schema": "arkhe-chain/v1",
      "v": 1,
      "created_at": "...",
      "workflow_id": "deploy/pr-42",
      "workflow_metadata": {},
      "bundles": [ /* Bundle */ ],
      "links": [ { "from": "<id>", "to": "<id>", "step_name": "deploy", "sequence": 1 } ],
      "chain_id": "<sha256-hex>"
    }

## 4. Canonical Form

### 4.1 JSON Canonicalization

    json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

Compatible with RFC 8785 for the field types used in ARP-1.

### 4.2 Hash

SHA-256 (FIPS 180-4). All `<sha256-hex>` fields are lowercase 64-char hex.

### 4.3 Signatures

- Ed25519 (RFC 8032) REQUIRED. 64 bytes, base64.
- ML-DSA-87 (FIPS 204) OPTIONAL. 4627 bytes, base64.

## 5. Verification

### 5.1 verify_receipt(receipt, actor_pubkey)

    1. Check receipt["v"] == 1
    2. body = {k: receipt[k] for k in SIGNED_FIELDS}
    3. id = sha256(canonical(body))
       if id != receipt["id"]: return (False, "id mismatch")
    4. if receipt["actor_key_id"] != key_id(actor_pubkey):
       return (False, "actor_key_id does not match pubkey")
    5. sig = base64_decode(receipt["signature_ed25519"])
       if not ed25519_verify(actor_pubkey, canonical(body), sig):
       return (False, "ed25519 signature invalid")
    6. return (True, "")

Fail-closed: any exception returns (False, reason).

### 5.2 verify_witness(att, witness_pubkey)

Same as 5.1 for fields: v, witness_id, witness_key_id, receipt_id,
witnessed_at, note. Signature at `att["signature"]`.
The witness receipt_id binding is verified by caller (5.3).

### 5.3 verify_bundle(bundle, offline=False)

    1. Check schema == "arkhe-bundle/v1"
    2. bundle_id == sha256(canonical(bundle without bundle_id))
    3. Parse actor_pubkey_pem
    4. verify_receipt(bundle["receipt"], actor_pubkey)
    5. For each witness in bundle["witnesses"]:
       - verify_witness(witness, witness_pubkey)
       - check witness["receipt_id"] == bundle["receipt"]["id"]
    6. If not offline: re-fetch anchors
    7. Return VerifyReport(ok=True, checks=[...])

### 5.4 verify_chain(chain, offline=False)

    1. Check schema == "arkhe-chain/v1"
    2. chain_id == sha256(canonical(chain without chain_id))
    3. For each bundle: verify_bundle(bundle, offline)
    4. For each link:
       - link["from"] == bundles[i]["bundle_id"]
       - link["to"] == bundles[i+1]["bundle_id"]
    5. Return ChainReport(ok, checks)

## 6. Anchoring

### 6.1 GitHub anchor

    { "kind": "github", "commit_sha": "<40-hex>",
      "commit_url": "https://github.com/owner/repo/commit/<sha>",
      "anchored_at": "..." }

Artifact stored at a path in a public GitHub repo, committed. Commit
timestamp is the anchor.

### 6.2 Bitcoin anchor (OpenTimestamps)

    { "kind": "bitcoin-ots", "ots_b64": "<base64 .ots proof>",
      "artifact_sha256": "<sha256-hex>", "anchored_at": "...",
      "confirmed": false }

When confirmed in a Bitcoin block, confirmed=true and block height is
recoverable from the proof.

## 7. Test Vectors

See specs/test-vectors/. Format:

    {
      "arp": 1,
      "type": "receipt|bundle|chain",
      "vectors": [
        { "name": "...", "description": "...", "input": {...},
          "output": {...}, "verify": { "ok": true|false, "reason_contains": "..." } }
      ]
    }

Deterministic seeds (for reproducibility):
- actor:    0x01 * 32
- witness1: 0x02 * 32
- witness2: 0x03 * 32

Any implementation MUST pass all vectors.

## 8. Security Considerations

### 8.1 What ARP-1 proves

- Integrity: bytes not modified after signing
- Order: previous_receipt links receipts into a chain
- Time: `at` chosen by actor; external anchors fix it further
- Attribution: a specific public key signed the receipt

### 8.2 What ARP-1 does NOT prove

- That the action occurred
- That the key is a human identity
- Absence of collusion among signers
- Absence of key theft
- Truth of data contents

### 8.3 Threat model

| Attack | Detection |
|---|---|
| Modify data after signing | id mismatch |
| Swap signature | Ed25519 verify fails |
| Forge previous_receipt | chain break |
| Add witness | witness sig fails |
| Re-anchor to different commit | GitHub commit immutable |
| Fake Bitcoin anchor | ots verify fails |
| Replay old receipt | at + previous_receipt |
| Corrupt bundle | bundle_id mismatch |
| Drop bundle from chain | links_count mismatch |

### 8.4 Known limitations

- No threshold signatures (single sig per receipt)
- No key revocation (key_id static)
- No key rotation
- No selective disclosure
- Chains are linear (no DAG)

Candidates for ARP-2.

## 9. IANA Considerations

### 9.1 Media types

- application/arkhe-receipt+json
- application/arkhe-witness+json
- application/arkhe-bundle+json
- application/arkhe-chain+json

### 9.2 Algorithm IDs

- ed25519-arkhe-v1
- ml-dsa-87-arkhe-v1

### 9.3 Schema registry

https://arkhe.dev/schema/v1/ (planned)

## 10. References

### Normative

- RFC 2119 (Requirements Language)
- RFC 3339 (Date and Time)
- RFC 8032 (Ed25519)
- RFC 8785 (JSON Canonicalization)
- FIPS 180-4 (SHA-256)
- NIST FIPS 204 (ML-DSA)
- OpenTimestamps https://opentimestamps.org/

### Informative

- RFC 6962 (Certificate Transparency)
- RFC 7515 (JWS)
- Sigstore https://www.sigstore.dev/

## Appendix A: Reference Implementation

https://github.com/MarcoValdovinos/arkhe-auth

- core/receipt.py — Receipt, sign_action, verify_receipt
- core/witness.py — Witness attestation
- core/bundle.py — Bundle create + verify
- core/chain.py — Chain create + verify
- api/anchor.py — GitHub anchor
- api/anchor_bitcoin.py — Bitcoin anchor (OTS)

## Appendix B: Test Vector Format

    specs/test-vectors/
    ├── receipts.json
    ├── bundles.json
    ├── chains.json
    ├── gen.py       (generator)
    └── validate.py  (validator)
