---
name: arkhe-bitcoin
description: Anchor a SHA256 hash to Bitcoin via OpenTimestamps. Use when user wants sovereign proof that does not depend on GitHub. Free, no wallet, uses public calendars. Use after arkhe-anchor for dual proof: GitHub + Bitcoin.
---

# Arkhe Bitcoin

GitHub = rapido. Bitcoin = para siempre.

## When to use
- User says: "bitcoin", "soberania", "que no dependa de GitHub", "prueba eterna"
- User wants proof that survives GitHub shutdown

## Workflow
1. Compute hash: sha256sum <file>
2. Stamp: ./skills/arkhe-bitcoin/scripts/stamp.sh <file>
   Creates <file>.ots (pending, calendar proof)
3. Wait / Upgrade: ./skills/arkhe-bitcoin/scripts/upgrade.sh <file>.ots
   When Bitcoin confirms, .ots becomes complete. Can take hours to days. Pending is still proof of submission.
4. Verify: ./skills/arkhe-bitcoin/scripts/verify-btc.sh <file>
   Must say SUCCESS / verified.

## Rules
- NEVER invent a .ots file. Always stamp via ots.
- NEVER promise instant Bitcoin confirmation. Pending = submitted, Complete = confirmed in block.
- OTS is free, uses public calendars. No private key, no wallet.
- Always keep GitHub anchor too. Dual proof: GitHub (fast) + Bitcoin (eternal).
- .ots files ARE public, safe to share. Keep them with the file.

## Example
Input: stamp public/index.html
Output: public/index.html.ots, Bitcoin attestation pending -> complete
