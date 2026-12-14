import json
from core.signer.signer import sign_artifact, verify_artifact, generate_keypair
from core.audit.merkle_audit import new_entry, merkle_root
def verify_and_audit(payload: bytes):
    priv, pub = generate_keypair()
    r = sign_artifact(priv, payload)
    sig = bytes.fromhex(r["signature"])
    ok = verify_artifact(pub, payload, sig)
    print("verify:", ok)
    print("payload_sha256:", r["payload_sha256"])
    print("public_key:", r["public_key"][:32])
    e = new_entry(payload, sig)
    print("artifact:", e.artifact_hash)
    print("root:", merkle_root([e]))
    return ok
if __name__ == "__main__":
    verify_and_audit(b"test_data")
