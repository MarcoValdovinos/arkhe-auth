#!/bin/bash
# Uso: ./skills/arkhe-bitcoin/scripts/verify-btc.sh public/index.html
set -e
FILE="$1"
echo "Verificando $FILE contra Bitcoin..."
ots verify "$FILE.ots"
