---
title: How to build a verifiable proof bundle
link_title: Build a proof bundle
subtitle: One file, offline verifiable, witness-attested
category: Crypto
layout: snippet
parent: /arkhe-auth
description: Bundle = receipt + actor pubkey + witnesses + anchors in one JSON. Verify offline.
created_at: 2026-12-30
updated: 2026-12-30
---

# Proof bundles

A bundle is a single JSON file containing everything needed to verify
an AI agent action offline:

- receipt (signed by actor)
- actor pubkey
- witness attestations (N parties who saw the receipt)
- external anchors (GitHub commits, Bitcoin txs)
- bundle_id (checksum)

## Quick start

    python3 -m api.bundle create receipt.json actor.pub --out bundle.json
    python3 -m api.bundle witness bundle.json witness.key --witness-id acme --trust high
    python3 -m api.bundle anchor bundle.json --kind github --commit-sha X --commit-url Y --anchored-at Z
    python3 -m api.bundle verify bundle.json --offline
    python3 -m api.bundle show bundle.json

## Trust model

- cryptographic integrity: receipt sig + witness sigs (offline verifiable)
- timing: witnesses (if honest) or anchors (if confirmed)
- actor authenticity: receipt sig, IF you trust the actor pubkey
- witness authenticity: witness sig, IF you trust that witness pubkey

Verify witness fingerprints out-of-band.

## Witness vs anchor

| | Witness | External anchor |
|---|---|---|
| Signs receipt id | Yes | Hash contained |
| Offline verifiable | Yes | Needs internet |
| Cheap, instant | Yes | Costs time/money |

## Tampering

- change receipt.data -> receipt_signature fails
- change receipt.id -> receipt_signature + witness_N fail
- change witness sig -> witness_N fails
- drop witness -> valid (weaker evidence)
- add fake witness -> its sig fails
- re-compute bundle_id after tamper -> receipt_sig still fails

## Demo

    python3 examples/demo-bundle.py
