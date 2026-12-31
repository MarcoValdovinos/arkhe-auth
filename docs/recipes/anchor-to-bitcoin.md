---
title: How to anchor a hash to Bitcoin with OpenTimestamps
link_title: Anchor to Bitcoin
subtitle: Timestamped proof outside GitHub
category: Crypto
layout: snippet
parent: /arkhe-auth
description: Stamp a sha256 with OpenTimestamps. Verify with ots verify. Cost is the Bitcoin tx fee.
created_at: 2026-12-31
updated: 2026-12-31
---

# Anchor to Bitcoin (OpenTimestamps)

## Install

    pip install opentimestamps-client

Provides the `ots` command.

## Stamp a hash

    python3 -m api.anchor_bitcoin stamp <hash64>

Writes a `.ots` proof (pending). Upload it to your anchor repo.

## Verify

    python3 -m api.anchor_bitcoin verify <hash64> <ots_b64>

Add `--upgrade` to upgrade a pending proof after the Bitcoin block is mined.

## Cost

OpenTimestamps batches many hashes into one Bitcoin tx. Marginal cost
per anchor is effectively the tx fee divided by the batch size; for a
single anchor, the tx fee (~$0.02–0.05) is the visible cost.

## Why this is the toll

GitHub anchoring is free and centralized. Bitcoin anchoring is the
paid, decentralized, long-term proof. It's what auditors and regulators
accept as independent of any platform.

## In a bundle

Add the anchor to the bundle's `anchors` list:

    {
      "kind": "bitcoin-ots",
      "ots_b64": "<base64>",
      "artifact_sha256": "<hash>",
      "anchored_at": "<iso>",
      "commit_sha": "<github-commit-if-any>",
      "commit_url": "..."
    }

The bundle verifier treats `bitcoin-ots` as a note; the offline check
does not re-fetch the proof. Full verification runs `ots verify` with
the original hash file and the `.ots`.
