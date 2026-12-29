#!/bin/bash
# Uso: ./scripts/verify.sh <hash> <commit_sha>
set -e
python3 -m api.anchor --verify "$1" "$2"
