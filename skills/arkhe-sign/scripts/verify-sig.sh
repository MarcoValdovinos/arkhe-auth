#!/bin/bash
# Uso: ./skills/arkhe-sign/scripts/verify-sig.sh public/index.html
set -e
FILE="$1"
python3 - "$FILE" << 'PYEOF'
import sys, pathlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
f = pathlib.Path(sys.argv[1])
data = f.read_bytes()
sig = f.with_suffix(f.suffix + ".sig").read_bytes()
pub = serialization.load_pem_public_key((pathlib.Path.home()/".arkhe"/"keys"/"ed25519_public.pem").read_bytes())
try:
    pub.verify(sig, data)
    print("VERIFY: OK - firma valida, autor confirmado")
except InvalidSignature:
    print("VERIFY: FAIL - firma invalida, NO anclar")
    sys.exit(1)
PYEOF
