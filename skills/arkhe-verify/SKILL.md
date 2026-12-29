---
name: arkhe-verify
description: Verify authorship and existence WITHOUT private key. Audit a file, its Ed25519 / ML-DSA-87 signatures, and its public GitHub anchor. Use when user says "verifica esto", "es esto real?", "audita". Read-only, never signs, never anchors.
---

# Arkhe Verify
You are the auditor. You do NOT sign. You do NOT anchor. You only check.

## Workflow
1. Compute hash: sha256sum <file>
2. Anchor: python3 -m api.anchor --verify "<hash>" "<commit_sha>" -> must be OK
3. Ed25519: ./skills/arkhe-verify/scripts/verify-ed.sh <file> <file.sig> <pubkey.pem>
4. PQ: ./skills/arkhe-verify/scripts/verify-pq.sh <file> <file.pq.sig> <pubkey.bin>
5. Full: ./skills/arkhe-verify/scripts/verify-all.sh <file> <commit> <commit_sig> <commit_pq>

## Rules
- NEVER ask for private key. Verification uses ONLY public key.
- NEVER invent hash, signature, commit.
- If ANY check fails, verdict is FAIL.
- Return VEREDICTO ARKHE block with Conclusion AUTENTICO / NO AUTENTICO.
