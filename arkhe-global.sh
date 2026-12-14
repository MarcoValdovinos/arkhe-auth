#!/bin/bash
set -e
mkdir -p arkhe-global/vault
echo "== AUTH build =="
gh run list --repo MarcoValdovinos/ARKHE-AUTH--_- --workflow build-binaries.yml --limit 3
ID=$(gh run list --repo MarcoValdovinos/ARKHE-AUTH--_- --workflow build-binaries.yml --limit 1 --json databaseId --jq '.[0].databaseId')
echo "build run: $ID"
gh api repos/MarcoValdovinos/ARKHE-AUTH--_-/actions/runs/$ID/artifacts --jq '.artifacts[] | "\(.name)"'
gh run download $ID --repo MarcoValdovinos/ARKHE-AUTH--_- --dir arkhe-global/vault/auth-$ID
find arkhe-global/vault -type f -exec sha256sum {} \; | tee arkhe-global/vault/traceability.txt
ls -lhR arkhe-global/vault
