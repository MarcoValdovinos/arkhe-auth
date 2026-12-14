import json, time
from datetime import datetime, timezone
from core.signer.signer import sign_artifact, generate_keypair
from core.audit.merkle_audit import new_entry, merkle_root
def save_audit(payload: bytes):
    priv, pub = generate_keypair()
    r = sign_artifact(priv, payload)
    sig = bytes.fromhex(r["signature"])
    e = new_entry(payload, sig)
    root = merkle_root([e])
    ts = datetime.now(timezone.utc).isoformat()
    data = {"timestamp": ts, "audit_hash": e.artifact_hash, "signature": r["signature"], "public_key": r["public_key"], "payload_sha256": r["payload_sha256"], "merkle_root": root}
    fname = f"audit_{int(time.time())}.json"
    open(fname, "w").write(json.dumps(data, indent=2))
    print("saved:", fname)
    print(json.dumps(data, indent=2))
    return fname
if __name__ == "__main__":
    save_audit(b"test_data")
