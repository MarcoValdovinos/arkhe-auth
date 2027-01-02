# ARP-1 — Arkhe Receipt Protocol v1

This directory contains the formal specification and test vectors for
ARP-1, a protocol for portable, verifiable receipts of AI agent actions.

## Files

- **[arp-1.md](arp-1.md)** — the specification (draft)
- **[test-vectors/](test-vectors/)** — golden vectors for interoperability
- **[test-vectors/gen.py](test-vectors/gen.py)** — vector generator
- **[test-vectors/validate.py](test-vectors/validate.py)** — validator

## Status

- **Version**: 1.0.0
- **Status**: Draft (pre-IETF)
- **Draft name** (future): `draft-valdovinos-arkhe-receipt-01`

## Test vectors

The 11 vectors in `test-vectors/` are deterministic. Fixed seeds:

| Role | Seed |
|---|---|
| actor | `0x01 * 32` |
| witness-1 | `0x02 * 32` |
| witness-2 | `0x03 * 32` |

Validate your implementation:

    python3 specs/test-vectors/validate.py

Any implementation MUST pass all vectors.

## Implementing ARP-1

Minimal implementation:
1. Parse JSON with RFC 8785-compatible canonicalization
2. Implement `verify_receipt` (§5.1)
3. Implement `verify_bundle` (§5.3)
4. Implement `verify_chain` (§5.4)
5. Run `validate.py`

Non-goals: signing is not required to verify. A verifier is ~100 lines
in any language.

## Reference implementations

| Language | Repo | Status |
|---|---|---|
| Python | [arkhe-auth](https://github.com/MarcoValdovinos/arkhe-auth) | reference |

Contributions welcome: a Rust/Go/JS implementation that passes
`validate.py` is a strong signal of spec clarity.

## Prior art

| Standard | Overlap | Difference |
|---|---|---|
| RFC 6962 (CT) | Merkle log | ARP-1 uses linear chains of bundles, not log |
| RFC 7515 (JWS) | signed JSON | ARP-1 simpler, agent-specific |
| Sigstore | witnesses | ARP-1 witnesses are generic, no PKI required |
| OpenTimestamps | blockchain anchor | ARP-1 makes it optional, layered |

## Feedback

GitHub issues: https://github.com/MarcoValdovinos/arkhe-auth/issues
