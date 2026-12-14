import json, glob, pathlib, hashlib
from core.audit.merkle_audit import new_entry, merkle_root
j = sorted(glob.glob("audit_final_*.json"))[-1]
d = json.loads(pathlib.Path(j).read_text())
payload = b"test_data"
sig = bytes.fromhex(d["signature"])
e = new_entry(payload, sig)
real = merkle_root([e])
print("real:", real)
print("json:", d["merkle_root"])
print("real == json:", real == d["merkle_root"])
claude = hashlib.sha256((d["payload_sha256"] + "test_signer" + hashlib.sha256(d["signature"].encode()).hexdigest() + hashlib.sha256("test_metadata".encode()).hexdigest()).encode()).hexdigest()
print("claude concat:", claude)
print("claude == json:", claude == d["merkle_root"])
