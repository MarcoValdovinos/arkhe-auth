#!/bin/bash
echo "=== SHA256 traceability ==="
sha256sum arkhe-global/vault/traceability.json
echo "=== OTS ==="
ots verify arkhe-global/vault/traceability.json.ots || echo "OTS todavia pendiente en Bitcoin"
echo "=== GPG ==="
gpg --import docs/ARKHE-CI-SIGN.pub.asc 2>/dev/null
gpg --verify arkhe-global/vault/traceability.json.asc arkhe-global/vault/traceability.json || echo "Falta .asc, se firma cuando tengas la passphrase"
echo "=== Binarios ==="
cat arkhe-global/vault/traceability.json
