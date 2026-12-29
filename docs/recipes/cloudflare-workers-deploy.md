---
title: How to deploy arkhe-auth to Cloudflare Workers
link_title: Deploy arkhe-auth
subtitle: Single-deployer via Cloudflare Workers Builds
category: Devops
layout: snippet
parent: /arkhe-auth
description: Push to main; Cloudflare Workers Builds deploys public/ to https://arkhe-auth.legadodigitalkronos.workers.dev.
last_verified_with: wrangler 4.177.0
created_at: 2026-12-28
updated: 2026-12-28
---

# How to deploy arkhe-auth

## Current model

Single deployer: Cloudflare Workers Builds connected to MarcoValdovinos/ARKHE-AUTH--_-.
No GitHub Actions deploy workflow (removed in commits ff2a670 and 8f6e34d).

## Trigger

    git push origin main

Cloudflare Workers Builds auto-deploys (~30-60s).

## Config

wrangler.jsonc:

    {
      "name": "arkhe-auth",
      "compatibility_date": "2026-12-27",
      "previews": {},
      "assets": { "directory": "./public" }
    }

- assets.directory -> ./public (contains index.html)
- previews: {} -> required for Dependabot PR previews

## Verify

    curl -s https://arkhe-auth.legadodigitalkronos.workers.dev | grep -o arkhe-auth

## Blocked from public access

.assetsignore excludes: .git/, .github/, src/, tests/, __pycache__/, wrangler.jsonc.
