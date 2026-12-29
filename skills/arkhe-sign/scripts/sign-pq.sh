#!/bin/bash
# Uso: ./skills/arkhe-sign/scripts/sign-pq.sh public/index.html
set -e
FILE="$1"
python3 - "$FILE" << 'PYEOF'
import sys, pathlib, hashlib
from cryptography.hazmat.primitives import serialization
f = pathlib.Path(sys.argv[1])
data = f.read_bytes()
priv = serialization.load_pem_private_key((pathlib.Path.home()/".arkhe"/"keys"/"mldsa87_private.pem").read_bytes(), password=None)
sig = priv.sign(data)
sig_path = pathlib.Path(str(f) + ".pq.sig")
sig_path.write_bytes(sig)
print(f"PQ SIGNED: {f}")
print(f"PQ SIG: {sig_path} ({len(sig)} bytes)")
print(f"SHA256: {hashlib.sha256(data).hexdigest()}")
print(f"PQ SIG_SHA256: {hashlib.sha256(sig).hexdigest()}")
PYEOF
