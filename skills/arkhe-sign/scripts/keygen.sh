#!/bin/bash
set -e
mkdir -p ~/.arkhe/keys
python3 - << 'PYEOF'
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
import pathlib
d = pathlib.Path.home() / ".arkhe" / "keys"
d.mkdir(parents=True, exist_ok=True)
priv_path = d / "ed25519_private.pem"
pub_path = d / "ed25519_public.pem"
if priv_path.exists():
    print(f"KEY EXISTS: {priv_path}")
else:
    priv = Ed25519PrivateKey.generate()
    priv_path.write_bytes(priv.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    pub_path.write_bytes(priv.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    print(f"KEY GENERATED: {priv_path}")
    print(f"PUB: {pub_path}")
PYEOF
