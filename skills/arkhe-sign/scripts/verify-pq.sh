#!/bin/bash
# Uso: ./skills/arkhe-sign/scripts/verify-pq.sh public/index.html
set -e
FILE="$1"
python3 - "$FILE" << 'PYEOF'
import sys, pathlib
sys.path.insert(0, ".")
from pq_real import verify
f = pathlib.Path(sys.argv[1])
data = f.read_bytes()
sig = pathlib.Path(str(f) + ".pq.sig").read_bytes()
pk = (pathlib.Path.home()/".arkhe"/"keys"/"mldsa87_public.bin").read_bytes()
ok = verify(pk, data, sig)
print(f"PQ VERIFY: {'OK - firma post-cuantica valida' if ok else 'FAIL - NO anclar'}")
sys.exit(0 if ok else 1)
PYEOF
