#!/bin/bash
# Uso: ./skills/arkhe-sign/scripts/sign-pq.sh public/index.html
set -e
FILE="$1"
python3 - "$FILE" << 'PYEOF'
import sys, pathlib, hashlib
sys.path.insert(0, ".")
from pq_real import sign
f = pathlib.Path(sys.argv[1])
data = f.read_bytes()
sk = (pathlib.Path.home()/".arkhe"/"keys"/"mldsa87_private.bin").read_bytes()
sig = sign(sk, data)
sig_path = pathlib.Path(str(f) + ".pq.sig")
sig_path.write_bytes(sig)
print(f"PQ SIGNED: {f}")
print(f"PQ SIG: {sig_path} ({len(sig)} bytes, debe ser 4627)")
print(f"SHA256: {hashlib.sha256(data).hexdigest()}")
print(f"PQ SIG_SHA256: {hashlib.sha256(sig).hexdigest()}")
PYEOF
