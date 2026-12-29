#!/bin/bash
# Uso: ./skills/arkhe-verify/scripts/verify-ed.sh <file> <file.sig> <pubkey.pem>
# Si no pasas pubkey, usa la tuya local para probar
set -e
FILE="$1"; SIG="$2"; PUB="${3:-$HOME/.arkhe/keys/ed25519_public.pem}"
python3 - "$FILE" "$SIG" "$PUB" << 'PYEOF'
import sys, pathlib
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
f = pathlib.Path(sys.argv[1]); sig = pathlib.Path(sys.argv[2]).read_bytes()
pub = serialization.load_pem_public_key(pathlib.Path(sys.argv[3]).read_bytes())
try:
    pub.verify(sig, f.read_bytes())
    print("VERIFY: OK - Ed25519 valida con llave publica")
except InvalidSignature:
    print("VERIFY: FAIL - firma no corresponde a esta llave publica")
    sys.exit(1)
PYEOF
