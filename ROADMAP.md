# Roadmap

## Current Status (v1.1.2)

- ✅ Functional CLI: `arkhe-auth demo`, `sign`, `verify`, `version`
- ✅ PyPI package published
- ✅ Ed25519 signing
- ✅ Post-quantum ready (ML-DSA-87, ML-KEM-768 via liboqs)
- ✅ GPG-signed commits
- ✅ Releases with sigstore provenance
- ✅ OpenSSF Scorecard integrated
- ✅ CII Best Practices baseline-2
- ✅ GitHub Pages site

## v1.2.0 (Q1 2027)
- [ ] Full ML-DSA-87 implementation (currently Ed25519 is the default)
- [ ] JSON output for `arkhe-auth verify --json`
- [ ] `arkhe-auth sign --file` for arbitrary files
- [ ] Batch verification mode
- [ ] Integration tests for PyPI install on clean environments

## v1.3.0 (Q2 2027)
- [ ] OpenTimestamps integration in CLI
- [ ] `arkhe-auth ots verify` subcommand
- [ ] Multi-signature support (threshold signatures)
- [ ] Hardware wallet support (Ledger/Trezor)
- [ ] ARM64 binaries for Linux

## v2.0.0 (Q3 2027)
- [ ] Smart contract integration (ArkheDAO.sol, ArkheLicense.sol)
- [ ] On-chain attribution records
- [ ] 51/49 governance implementation
- [ ] DAO LLC registration (Marshall Islands)
- [ ] Commercial license flow

## Future (No date)
- [ ] REST API server (`arkhe-auth serve`)
- [ ] Web UI for verification
- [ ] Integration with popular CI/CD systems
- [ ] Mobile app (iOS/Android)
- [ ] Academic paper publication (Zenodo DOI)
- [ ] External security audit

## How to Suggest Features

Open an issue at https://github.com/MarcoValdovinos/arkhe-auth/issues with the `enhancement` label.
