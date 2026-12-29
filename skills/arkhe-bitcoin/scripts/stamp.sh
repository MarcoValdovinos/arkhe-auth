#!/bin/bash
# Uso: ./skills/arkhe-bitcoin/scripts/stamp.sh public/index.html
set -e
FILE="$1"
if [ -z "$FILE" ]; then echo "Uso: stamp.sh <archivo>"; exit 1; fi
HASH=$(sha256sum "$FILE" | awk '{print $1}')
echo "hash: $HASH"
echo "Stamping to Bitcoin via OpenTimestamps calendars..."
ots stamp "$FILE"
ls -lh "$FILE.ots"
echo "STAMPED: $FILE.ots creado (pending, esperando confirmacion Bitcoin)"
echo "Para verificar luego: ./skills/arkhe-bitcoin/scripts/verify-btc.sh $FILE"
