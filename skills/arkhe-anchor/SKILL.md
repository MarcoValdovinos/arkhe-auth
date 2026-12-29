---
name: arkhe-anchor
description: Anchor an artifact hash to a public GitHub commit as timestamped proof. Use when user wants to prove existence, authorship, or integrity of a file at a point in time. Creates a verifiable public commit in arkhe-anchors repo.
---

# Arkhe Anchor

You anchor SHA256 hashes, never files. Never upload private content.

## When to use
- User says: "ancla esto", "anchor this", "prueba que esto existia", "timestamp this"
- User wants public, verifiable proof of a file

## Workflow

1. Compute hash (never trust user-provided hash):
   `sha256sum <file>`

2. Anchor:
   `python3 -m api.anchor "<hash>" '{"file":"<path>"}'`

3. Return to user:
   - commit_sha
   - commit_url
   - path

4. Verify (always offer):
   `python3 -m api.anchor --verify "<hash>" "<commit_sha>"`

## Rules
- NEVER anchor a file that contains secrets, keys, passwords.
- NEVER invent a hash. Always compute it with sha256sum.
- If `gh` is not authenticated, stop and tell user to run `gh auth login`.
- Anchor repo is public by design: MarcoValdovinos/arkhe-anchors
- Schema is arkhe-anchor/v1

## Example
Input: anchor public/index.html
Output: commit 9a73b4b... at anchors/2026-12-29/<hash>.json

## Failure
If syntax error in api/anchor.py, do NOT rewrite whole file. Use AST repair loop.
