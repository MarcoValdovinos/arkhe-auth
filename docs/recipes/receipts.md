---
title: How to sign and verify portable receipts
link_title: Sign and verify receipts
subtitle: Portable, offline-verifiable proof of agent actions
category: Crypto
layout: snippet
parent: /arkhe-auth
description: core.receipt.sign_action produces a detached JSON receipt. Anyone with the actor public key verifies offline. Chain via previous_receipt.
last_verified_with: cryptography 51.0.1, Ed25519
created_at: 2026-12-29
updated: 2026-12-29
---

# Sign and verify portable receipts

A receipt is a signed JSON statement of: this actor did this action to
this data at this time. Unlike the ledger (server-side), a receipt
travels with the action: paste it into a PR comment, a Slack message,
an email, a JSON log line. Anyone holding it can verify offline.

## Format

    {
      "v": 1,
      "actor": "claude-code@mymachine",
      "actor_key_id": "ab12cd34ef567890",
      "action": "deploy",
      "at": "2026-12-29T12:00:00Z",
      "data": { "target": "production", "sha": "abc123" },
      "previous_receipt": "<sha256-hex>|null",
      "id": "<sha256-hex>",
      "signature_ed25519": "<b64>",
      "signature_ml_dsa_87": "<b64>|"
    }

## Sign

    from core.receipt import sign_action, load_privkey_pem

    priv = load_privkey_pem(open("demo-key.pem", "rb").read())
    r = sign_action(priv, "agent@org", "deploy", {"target": "prod"})
    receipt_dict = r.to_dict()

## Verify offline

    from core.receipt import verify_receipt, load_pubkey_pem

    pub = load_pubkey_pem(open("demo-key.pub", "rb").read())
    ok, err = verify_receipt(receipt_dict, pub)
    assert ok, err

## Chain

    r1 = sign_action(priv, "agent@org", "read", {"file": "a"})
    r2 = sign_action(priv, "agent@org", "deploy", {"file": "b"},
                     previous_receipt=r1.id)
    r3 = sign_action(priv, "agent@org", "notify", {"msg": "ok"},
                     previous_receipt=r2.id)

    from core.receipt import verify_chain
    ok, errors = verify_chain([r.to_dict() for r in (r1, r2, r3)], pub)

Tampering with data, signature, or previous_receipt is detected.

## Post-quantum signature (optional)

    from pq_real import keygen as pq_keygen, sign as pq_sign

    pq_pk, pq_sk = pq_keygen()
    r = sign_action(priv, "agent@org", "deploy", {"x": 1},
                    pq_sign=lambda body: pq_sign(pq_sk, body))

Both signatures cover the same signed body. Ed25519 is fast (every
verification); ML-DSA-87 is archival (long-term threat model).

## Anchor a receipt

The toll step. After signing, anchor the receipt id to a public commit:

    python3 -m api.anchor "$(echo -n "$RECEIPT_ID" | sha256sum | awk '{print $1}')"

The commit timestamp becomes the proof. Anyone with gh or a browser can
verify. Re-anchoring same hash same day is a no-op (idempotent).

## Demo

    python3 examples/demo-receipts.py

Writes examples/receipts-demo/ and exercises all three checks.
