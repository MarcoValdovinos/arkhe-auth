#!/bin/bash
set -e
mkdir -p ~/.arkhe/keys
python3 - << 'PYEOF'
from cryptography.hazmat.primitives.asymmetric import ml_dsa_87
from cryptography.hazmat.primitives import serialization
import pathlib
d = pathlib.Path.home() / ".arkhe" / "keys"
priv_path = d / "mldsa87_private.pem"
pub_path = d / "mldsa87_public.pem"
if priv_path.exists():
    print(f"PQ KEY EXISTS: {priv_path}")
else:
    priv = ml_dsa_87.MLDSA87PrivateKey.generate()
    priv_path.write_bytes(priv.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    pub_path.write_bytes(priv.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    print(f"PQ KEY GENERATED: {priv_path}")
    print(f"PQ PUB: {pub_path}")
    print("Tamanos FIPS 204: pub ~2592 bytes, sig ~4627 bytes")
PYEOF
