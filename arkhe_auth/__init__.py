import hashlib, time
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization

__version__ = "2.0.0"

def seal(data: bytes):
    priv = Ed25519PrivateKey.generate()
    sig = priv.sign(data)
    pub = priv.public_key().public_bytes(
        serialization.Encoding.Raw,
        serialization.PublicFormat.Raw
    )
    evidence = {
        "sha256": hashlib.sha256(data).hexdigest(),
        "signature": sig.hex(),
        "public_key": pub.hex(),
        "timestamp": int(time.time()),
        "version": __version__,
    }
    return evidence, priv

def verify(data: bytes, evidence: dict):
    try:
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(evidence["public_key"]))
        pub.verify(bytes.fromhex(evidence["signature"]), data)
        return hashlib.sha256(data).hexdigest() == evidence["sha256"]
    except Exception:
        return False
