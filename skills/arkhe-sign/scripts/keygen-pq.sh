#!/bin/bash
set -e
mkdir -p ~/.arkhe/keys
python3 - << 'PYEOF'
import pathlib, sys
sys.path.insert(0, ".")
from pq_real import keygen
d = pathlib.Path.home() / ".arkhe" / "keys"
priv_path = d / "mldsa87_private.bin"
pub_path = d / "mldsa87_public.bin"
if priv_path.exists():
    print(f"PQ KEY EXISTS: {priv_path}")
else:
    pk, sk = keygen()
    print(f"pk={len(pk)} sk={len(sk)} (debe ser 2592 / 4896)")
    pub_path.write_bytes(pk)
    priv_path.write_bytes(sk)
    print(f"PQ KEY GENERATED: {priv_path}")
    print(f"PQ PUB: {pub_path}")
PYEOF
