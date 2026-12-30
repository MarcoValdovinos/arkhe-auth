---
title: How to build a proof chain for a multi-step workflow
link_title: Build a proof chain
subtitle: Ordered bundles prove a workflow
category: Crypto
layout: snippet
parent: /arkhe-auth
description: A chain links N bundles in order. Tampering any step breaks the chain. Verifiable offline.
created_at: 2026-12-30
updated: 2026-12-30
---

# Proof chains

A chain links N bundles in sequence. Each link references two bundle
ids. Tampering any bundle breaks both that bundle AND the chain.

## Format

    {
      "schema": "arkhe-chain/v1",
      "v": 1,
      "created_at": "...",
      "workflow_id": "deploy/pr-42",
      "workflow_metadata": { "repo": "arkhe-auth" },
      "bundles": [bundle1, bundle2, bundle3],
      "links": [
        { "from": "<b1.id>", "to": "<b2.id>", "step_name": "decide", "sequence": 1 },
        { "from": "<b2.id>", "to": "<b3.id>", "step_name": "deploy", "sequence": 2 }
      ],
      "chain_id": "<sha256-hex>"
    }

## Create

    python3 -m api.chain create bundle1.json bundle2.json bundle3.json \\
        --workflow-id deploy/pr-42 --steps read,decide,deploy --out chain.json

## Verify offline

    python3 -m api.chain verify chain.json --offline

## Show

    python3 -m api.chain show chain.json

## What this proves

- Each bundle's receipt was signed by its actor
- Bundles are in the declared order
- chain_id matches its content
- All witnesses and anchors inside each bundle verify

## What this does NOT prove

- Actors were authorized to perform their steps (that's your access policy)
- The chain itself is anchored externally (anchor the chain_id separately)

## Anchoring the chain

    HASH=$(python3 -c "import json; print(json.load(open('chain.json'))['chain_id'])")
    python3 -m api.anchor "$HASH"

That anchors the entire workflow to a GitHub commit. Bitcoin next.

## Compose with receipt chains

Each bundle contains a receipt. The receipt's `previous_receipt` field
chains receipts at the actor level (single actor, hash chain). The
chain's `links` chain bundles at the workflow level (multi-actor,
ordering). Both can coexist.

## Demo

    python3 examples/demo-chain.py
