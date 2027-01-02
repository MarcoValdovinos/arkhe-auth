# ARKHE-AUTH

Forensic Human-AI Attribution Protocol with Ed25519 + SHA-256 [51/49 PROPUESTA]

[![CII Best Practices](https://www.bestpractices.dev/projects/19046/badge)](https://www.bestpractices.dev/projects/19046)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/MarcoValdovinos/arkhe-auth/badge)](https://scorecard.dev/viewer/?uri=github.com/MarcoValdovinos/arkhe-auth) [![deps.dev](https://img.shields.io/badge/deps.dev-arkhe--auth-blue)](https://deps.dev/pypi/arkhe-auth) [![Socket](https://socket.dev/pypi/package/arkhe-auth/badge)](https://socket.dev/pypi/package/arkhe-auth) [![piwheels](https://img.shields.io/badge/piwheels-arkhe--auth-blue)](https://www.piwheels.org/project/arkhe-auth/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)


## Standard

ARKHE-AUTH implements **ARP-1** (Arkhe Receipt Protocol, version 1) — a
formal protocol for portable, verifiable receipts of AI agent actions.

See [specs/arp-1.md](specs/arp-1.md) for the specification and
[specs/test-vectors/](specs/test-vectors/) for interoperability vectors.

## What it does

ARKHE-AUTH is a forensic API for auditing AI agents. It provides:

- **HMAC verification** — tamper-evident records of agent actions
- **Hash chain** — cryptographic proof of ordering and integrity
- **Ed25519 signing** - Ed25519 + SHA-256 tamper-evident signatures
- **51/49 governance [PROPUESTA]** - propuesta de gobernanza humana mayoritaria, no contratos on-chain en este wheel

## Problem it solves

Current AI agent frameworks cannot prove what an agent did, when, or who authorized it. ARKHE-AUTH provides HMAC + Ed25519 tamper-evident records with hash chain. Bitcoin / OpenTimestamps no incluido en este wheel.

## Quick start

