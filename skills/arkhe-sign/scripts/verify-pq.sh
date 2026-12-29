#!/bin/bash
# Uso: ./skills/arkhe-sign/scripts/verify-pq.sh public/index.html
set -e
FILE="$1"
python3 - "$FILE" << 'PYEOF'
import sys, pathlib
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
f = pathlib.Path(sys.argv[1])
data = f.read_bytes()
sig = pathlib.Path(str(f) + ".pq.sig").read_bytes()
pub = serialization.load_pem_public_key((pathlib.Path.home()/".arkhe"/"keys"/"mldsa87_public.pem").read_bytes())
try:
    pub.verify(sig, data)
    print("PQ VERIFY: OK - firma post-cuantica valida")
except InvalidSignature:
    print("PQ VERIFY: FAIL - NO anclar")
    sys.exit(1)
PYEOF
