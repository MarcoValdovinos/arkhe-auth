#!/bin/bash
# Uso: ./skills/arkhe-sign/scripts/sign-file.sh public/index.html
set -e
FILE="$1"
if [ -z "$FILE" ]; then echo "Uso: sign-file.sh <archivo>"; exit 1; fi
python3 - "$FILE" << 'PYEOF'
import sys, pathlib, hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
f = pathlib.Path(sys.argv[1])
data = f.read_bytes()
priv = serialization.load_pem_private_key((pathlib.Path.home()/".arkhe"/"keys"/"ed25519_private.pem").read_bytes(), password=None)
sig = priv.sign(data)
sig_path = f.with_suffix(f.suffix + ".sig")
sig_path.write_bytes(sig)
print(f"SIGNED: {f}")
print(f"SIG: {sig_path} ({len(sig)} bytes)")
print(f"SHA256: {hashlib.sha256(data).hexdigest()}")
print(f"SIG_SHA256: {hashlib.sha256(sig).hexdigest()}")
PYEOF
