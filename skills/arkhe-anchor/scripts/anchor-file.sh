#!/bin/bash
# Uso: ./scripts/anchor-file.sh public/index.html
set -e
FILE="$1"
if [ -z "$FILE" ]; then echo "Uso: anchor-file.sh <archivo>"; exit 1; fi
HASH=$(sha256sum "$FILE" | awk '{print $1}')
echo "hash: $HASH"
python3 -m api.anchor "$HASH" "{\"file\":\"$FILE\"}"
