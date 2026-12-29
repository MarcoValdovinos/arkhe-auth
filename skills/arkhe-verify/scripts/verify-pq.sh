#!/bin/bash
# Uso: ./skills/arkhe-verify/scripts/verify-pq.sh <file> <file.pq.sig> <pubkey.bin>
set -e
FILE="$1"; SIG="$2"; PUB="${3:-$HOME/.arkhe/keys/mldsa87_public.bin}"
python3 - "$FILE" "$SIG" "$PUB" << 'PYEOF'
import sys, pathlib
sys.path.insert(0, ".")
from pq_real import verify
f = pathlib.Path(sys.argv[1]); sig = pathlib.Path(sys.argv[2]).read_bytes()
pk = pathlib.Path(sys.argv[3]).read_bytes()
ok = verify(pk, f.read_bytes(), sig)
print(f"PQ VERIFY: {'OK - ML-DSA-87 valida con llave publica' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
PYEOF
