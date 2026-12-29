# Arkhe Skills

Skills for AI agents to use Arkhe Auth as infrastructure.

## Available

- [arkhe-anchor](arkhe-anchor/SKILL.md) - Anchor SHA256 hash to public GitHub commit as timestamped proof. `scripts/anchor-file.sh <file>`

## How agents use it
1. Read `skills/arkhe-anchor/SKILL.md`
2. Run `scripts/anchor-file.sh <file>`
3. Return commit_sha + commit_url

## Rules
- Anchor hashes, never files.
- Never anchor secrets.
- Verify with `python3 -m api.anchor --verify <hash> <commit_sha>`

- [arkhe-sign](arkhe-sign/SKILL.md) - Sign with Ed25519, verify fail-closed, then anchor. `scripts/sign-file.sh <file>`
- [arkhe-verify](arkhe-verify/SKILL.md) - Audit only, no private key. `scripts/verify-all.sh <file> <commit> <commit_sig> <commit_pq>`
- [arkhe-verify](arkhe-verify/SKILL.md) - Audit only, no private key. scripts/verify-all.sh <file> <commit> <commit_sig> <commit_pq>
- [arkhe-bitcoin](arkhe-bitcoin/SKILL.md) - Anchor to Bitcoin via OpenTimestamps, no wallet. scripts/stamp.sh <file>
