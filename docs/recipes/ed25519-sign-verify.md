---
title: How to sign and verify with Ed25519 in arkhe-auth
link_title: Ed25519 sign/verify
subtitle: Ed25519 + SHA-256 with negative test cases
category: Crypto
layout: snippet
parent: /arkhe-auth
description: Use core.verifier.verifier.verify_ed25519_b64 and signer helpers. Negative cases: tampered data, tampered signature, missing key all return False.
last_verified_with: cryptography 51.0.1, Ed25519 RFC 8032
created_at: 2026-12-28
updated: 2026-12-28
---

# Ed25519 sign/verify

## File-based verify (b64 signature, PEM pubkey)

    from core.verifier.verifier import verify_ed25519_b64
    ok = verify_ed25519_b64(
        "solfeggio.sha256.sig",
        "solfeggio.sha256",
        "arkhe-key.pub",
    )
    assert ok is True

## Sign / verify with cryptography directly

    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey, Ed25519PublicKey,
    )
    from cryptography.hazmat.primitives import serialization

    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()
    sig = priv.sign(b"message")

    pub.verify(sig, b"message")  # raises InvalidSignature if wrong

## Tests

    pytest tests/test_verify_ed25519.py -v

Expected: 4 passed

    1. test_solfeggio_signature_valid          -> True
    2. test_tampered_data_rejected             -> False
    3. test_tampered_signature_rejected        -> False
    4. test_missing_key_returns_false          -> False

The verifier is fail-closed: any exception (FileNotFoundError, ValueError,
InvalidSignature, TypeError) returns False.
