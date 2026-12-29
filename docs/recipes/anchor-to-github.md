---
title: How to anchor a hash to GitHub
link_title: Anchor to GitHub
subtitle: Public, timestamped proof via a commit
category: Crypto
layout: snippet
parent: /arkhe-auth
description: Anchor an sha256 to a public GitHub repo. The commit is the proof; anyone can verify with gh or a browser.
last_verified_with: gh 2.108.0
created_at: 2026-12-29
updated: 2026-12-29
---

# Anchor a hash to GitHub

## What this gives you

- A public, timestamped commit containing your sha256
- Anyone with `gh` or a browser can verify
- Append-only (re-anchoring same hash same day is a no-op)
- Free: one GitHub commit

## The toll model

| Action | Cost |
|---|---|
| Sign / verify / read ledger locally | free (MIT) |
| Anchor to GitHub (this module) | free for you, but it is the "toll" service you operate |
| Anchor to Bitcoin (later) | paid, tx fee |
| Retained receipt with SLA | paid |
| `arkhe-verified` badge | paid |

## One-time setup

    gh repo create arkhe-anchors --public \
      --description "arkhe-auth public anchors (append-only proof)"

    B64=$(python3 -c "import base64; print(base64.b64encode(b'# arkhe-anchors\n').decode())")
    gh api -X PUT repos/MarcoValdovinos/arkhe-anchors/contents/README.md \
      -f message="init: readme" -f content="$B64" -f branch="main"

## Usage

    cd ~/arkhe-auth

    HASH=$(sha256sum public/index.html | awk '{print $1}')
    python -m api.anchor "$HASH"

    # with metadata
    python -m api.anchor "$HASH" '{"file":"public/index.html","env":"prod"}'

## Output

    {
      "commit_sha": "…",
      "commit_url": "https://github.com/MarcoValdovinos/arkhe-anchors/commit/…",
      "path": "anchors/2026-12-29/<hash>.json",
      "payload": { "schema": "arkhe-anchor/v1", … },
      "created_at": "2026-12-29T…Z"
    }

## Verify

    python -m api.anchor --verify "$HASH" <commit_sha>

Or from a browser: open `commit_url`, inspect `anchors/…/<hash>.json`.

## Env vars

    ARKHE_ANCHOR_REPO     default "MarcoValdovinos/arkhe-anchors"
    ARKHE_ANCHOR_BRANCH   default "main"
