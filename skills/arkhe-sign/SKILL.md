---
name: arkhe-sign
description: Sign a file with Ed25519 (fast) or ML-DSA-87 (post-quantum, FIPS 204), verify the signature, then anchor the hash as public proof. Use when user wants to prove authorship, not just existence. Use before arkhe-anchor when authorship matters.
---

# Arkhe Sign

You prove WHO, not just WHAT.

## When to use
- User says: "firma esto", "sign this", "prueba que yo lo hice", "esto es mio"
- User wants authorship + timestamp

## Workflow - NEVER skip steps

1. Check keys:
   `ls ~/.arkhe/keys/ 2>/dev/null || echo "NO KEYS"`

2. If NO KEYS, generate Ed25519 keypair:
   `./skills/arkhe-sign/scripts/keygen.sh`

3. Sign file:
   `./skills/arkhe-sign/scripts/sign-file.sh <file>`
   Output: <file>.sig + <file>.pub + sha256

4. Verify locally (fail-closed):
   `./skills/arkhe-sign/scripts/verify-sig.sh <file>`

5. Anchor hash of file + signature:
   `./skills/arkhe-anchor/scripts/anchor-file.sh <file>`
   Then also anchor the .sig file if user wants full proof.

6. Return to user:
   - signature file
   - public key
   - commit_sha
   - commit_url
   - verify command

## Rules
- NEVER sign a file with secrets inside.
- NEVER share private key. Private key stays in ~/.arkhe/keys/, never in repo.
- NEVER invent a signature. Always verify after signing.
- Ed25519 = default, fast, for everyday.
- ML-DSA-87 = post-quantum, use when user says "quantum", "FIPS 204", "futuro", or for high-value docs.
- If verify fails, STOP. Do not anchor. Tell user signature is invalid.

## Example
Input: sign public/index.html
Output: public/index.html.sig + pubkey + anchor 94d8616...

## PQ Variant - ML-DSA-87 (FIPS 204)
- Use for high-value docs, long-term authorship, "quantum-proof".
- Keygen: ./skills/arkhe-sign/scripts/keygen-pq.sh
- Sign: ./skills/arkhe-sign/scripts/sign-pq.sh <file> -> <file>.pq.sig (~4627 bytes)
- Verify: ./skills/arkhe-sign/scripts/verify-pq.sh <file>
- Anchor the .pq.sig file too, like you did with .sig
- Rule: Ed25519 for everyday, ML-DSA-87 for what must survive 10+ years.
