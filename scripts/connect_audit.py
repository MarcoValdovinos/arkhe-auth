import json
from core.signer.signer import sign_artifact, generate_keypair
from core.audit.merkle_audit import new_entry, merkle_root
def sign_and_audit(payload: bytes):
    priv, pub = generate_keypair()
    r = sign_artifact(priv, payload)
    sig = r if isinstance(r, bytes) else json.dumps(r, sort_keys=True, default=str).encode()
    e = new_entry(payload, sig)
    print("artifact:", e.artifact_hash)
    print("signature:", e.signature_hash)
    print("root:", merkle_root([e]))
    print("payload_sha256:", r.get("payload_sha256") if isinstance(r, dict) else "no-dict")
    return e
if __name__ == "__main__":
    sign_and_audit(b"test_data")
