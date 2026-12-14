import json, glob, pathlib
from core.signer.signer import verify_artifact
from core.audit.merkle_audit import new_entry, merkle_root
j = sorted(glob.glob("audit_final_*.json"))[-1]
d = json.loads(pathlib.Path(j).read_text())
payload = b"test_data"
pub = bytes.fromhex(d["public_key"])
sig = bytes.fromhex(d["signature"])
ok = verify_artifact(pub, payload, sig)
e = new_entry(payload, sig)
root = merkle_root([e])
print("verify_artifact:", ok)
print("audit_hash == payload_sha256:", e.artifact_hash == d["payload_sha256"])
print("merkle_root recomputed == json:", root == d["merkle_root"])
print("merkle_root:", root)
