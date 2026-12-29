#!/bin/bash
# Uso: ./skills/arkhe-bitcoin/scripts/upgrade.sh public/index.html.ots
set -e
ots upgrade "$1"
echo "UPGRADED: revisa si ya esta confirmado en Bitcoin"
ots verify "$1" 2>&1 | head -n 20 || true
