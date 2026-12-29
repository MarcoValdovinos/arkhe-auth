---
title: How to sign and verify with ML-DSA-87 in arkhe-auth
link_title: ML-DSA-87 sign/verify
subtitle: Post-quantum sign, verify, and the NIST vector gap
category: Crypto
layout: snippet
parent: /arkhe-auth
description: Use pq_real.py for ML-DSA-87 keygen/sign/verify. FIPS 204 sizes: pk=2592 sk=4896 sig=4627. NIST vector pending download.
last_verified_with: dilithium-py 1.5.1, ML-DSA-87
created_at: 2026-12-28
updated: 2026-12-28
---

# ML-DSA-87 sign/verify

## Sizes (FIPS 204)

    pk = 2592 bytes
    sk = 4896 bytes
    sig = 4627 bytes

## Sign

    from pq_real import keygen, sign, verify

    pk, sk = keygen()
    sig = sign(sk, b"message")
    assert verify(pk, b"message", sig) is True

## Run the built-in self-tests

    python3 pq_real.py

Expected output:

    POSITIVO pk=2592 sig=4627 verify=True
    NEGATIVO firma alterada -> False, mensaje alterado -> False
    NIST SALTADO: falta ml-dsa-87-nist-vector.json

## NIST vector (pending)

The ACVP NIST vector file `ml-dsa-87-nist-vector.json` is not in the repo yet.
Download from https://github.com/usnistgov/ACVP-Server (ML-DSA-87, keygen+sign+verify).
Place at repo root; the test will use it.

## API level vs other artifacts

- API (pq_real.py)      -> ML-DSA-87 (2592 / 4896 / 4627)
- ARKHE-0001/0002-PQC   -> ML-DSA-65 (1952 / 4032 / 3309)
- Satoshi-sentinel      -> ML-DSA-44 (1312 / 2420)

Mixing levels is intentional (documented in satoshi-sentinel.md); a signature
made with one level does not verify with another.
