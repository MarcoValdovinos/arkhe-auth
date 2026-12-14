#!/usr/bin/env python3
"""ARKHE-AUTH v2.0.0 - Post-Quantum Human-AI Attribution Protocol."""
import sys, hashlib, base64, argparse, json, subprocess
from pathlib import Path
from datetime import datetime, timezone

VERSION = "2.0.0"
LOG_FILE = "arkhe-audit.jsonl"
GENESIS = "0" * 64

# ============ HASH CHAIN ============
def hash_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def hash_entry(entry):
    clean = {k: v for k, v in entry.items() if k not in ("prev_hash", "entry_hash")}
    return hashlib.sha256(json.dumps(clean, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def append_to_log(entry):
    p = Path(LOG_FILE)
    prev = GENESIS
    if p.exists():
        lines = p.read_text().strip().split("\n")
        if lines and lines[-1]:
            prev = json.loads(lines[-1]).get("entry_hash", GENESIS)
    entry["prev_hash"] = prev
    entry["timestamp"] = datetime.now(timezone.utc).isoformat()
    entry["entry_hash"] = hash_entry(entry)
    with open(p, "a") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
    return entry

def verify_chain():
    p = Path(LOG_FILE)
    if not p.exists():
        print("No audit log."); return True
    prev, count = GENESIS, 0
    for line in p.read_text().strip().split("\n"):
        if not line.strip(): continue
        count += 1
        try: e = json.loads(line)
        except: print(f"BROKEN: entry {count} invalid JSON"); return False
        if e.get("prev_hash") != prev:
            print(f"BROKEN: entry {count} prev_hash mismatch"); return False
        stored = e.pop("entry_hash", None)
        if stored != hash_entry(e):
            print(f"BROKEN: entry {count} hash mismatch"); return False
        prev = stored
    print(f"CHAIN OK: {count} entries verified")
    return True

# ============ CRYPTO ============
def have_pq():
    try:
        import oqs; return True
    except ImportError: return False

def have_classical():
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        return True
    except ImportError: return False

# ============ COMMANDS ============
def cmd_version(a):
    print(f"arkhe-auth {VERSION}"); return 0

def cmd_demo(a):
    print("ARKHE-AUTH Demo"); print("=" * 50)
    if not have_classical():
        print("ERROR: pip install cryptography"); return 1
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    doc = Path("demo-document.txt"); doc.write_text("ARKHE-AUTH demo\n")
    print(f"[1/4] Created {doc} ({doc.stat().st_size} bytes)")
    h = hash_file(doc); print(f"[2/4] SHA-256: {h[:32]}...")
    key = Ed25519PrivateKey.generate()
    sig = key.sign(doc.read_bytes())
    Path("demo-key.pem").write_bytes(key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()))
    Path("demo-document.txt.sig").write_text(base64.b64encode(sig).decode())
    print("[3/4] Signed with Ed25519")
    key.public_key().verify(sig, doc.read_bytes()); print("[4/4] VERIFIED")
    e = append_to_log({"action":"demo","file":str(doc),"hash":h,"algorithm":"Ed25519"})
    print(f"\nAudit: {e['entry_hash'][:16]}...\nHash:  {h}")
    return 0

def cmd_sign(a):
    f = Path(a.file)
    if not f.exists(): print(f"ERROR: {f} not found"); return 1
    kp = Path(a.key); msg = f.read_bytes()
    if a.pq:
        if not have_pq():
            print("ERROR: pip install liboqs-python"); return 1
        import oqs
        # Use a separate key file for ML-DSA-87
        pq_key = Path(str(kp).replace(".pem", "-pq.pem"))
        pq_pub = Path(str(pq_key) + ".pub")
        if pq_key.exists() and pq_pub.exists():
            sk = pq_key.read_bytes()
            if len(sk) != 4896:
                print(f"ERROR: {pq_key} is not a valid ML-DSA-87 key (got {len(sk)} bytes, expected 4896)")
                print(f"  Delete it and try again: rm {pq_key} {pq_pub}")
                return 1
            signer = oqs.Signature("ML-DSA-87", sk)
        else:
            signer = oqs.Signature("ML-DSA-87")
            pub = signer.generate_keypair()
            pq_key.write_bytes(signer.export_secret_key())
            pq_pub.write_bytes(pub)
            print(f"Generated ML-DSA-87 keypair: {pq_key}")
        sig = signer.sign(msg); algo = "ML-DSA-87"
    else:
        if not have_classical(): print("ERROR: pip install cryptography"); return 1
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        if kp.exists():
            key = serialization.load_pem_private_key(kp.read_bytes(), password=None)
        else:
            key = Ed25519PrivateKey.generate()
            kp.write_bytes(key.private_bytes(serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            print(f"Generated Ed25519 keypair: {kp}")
        sig = key.sign(msg); algo = "Ed25519"
    Path(str(f) + ".sig").write_text(base64.b64encode(sig).decode())
    h = hash_file(f)
    append_to_log({"action":"sign","file":str(f),"hash":h,"algorithm":algo})
    print(f"Signed:    {f}\nSig:       {f}.sig\nAlgorithm: {algo}\nHash:      {h}")
    return 0

def cmd_verify(a):
    f, s, k = Path(a.file), Path(a.sig), Path(a.key)
    for p in [f, s, k]:
        if not p.exists(): print(f"ERROR: {p} not found"); return 1
    sig = base64.b64decode(s.read_text()); msg = f.read_bytes()
    if a.pq:
        if not have_pq(): print("ERROR: liboqs not installed"); return 1
        import oqs
        pq_key = Path(str(k).replace(".pem", "-pq.pem"))
        pub_path = Path(str(pq_key) + ".pub")
        if not pub_path.exists(): print(f"ERROR: {pub_path} not found"); return 1
        valid = oqs.Signature("ML-DSA-87").verify(msg, sig, pub_path.read_bytes())
    else:
        if not have_classical(): print("ERROR: cryptography not installed"); return 1
        from cryptography.hazmat.primitives import serialization
        key = serialization.load_pem_private_key(k.read_bytes(), password=None)
        try: key.public_key().verify(sig, msg); valid = True
        except: valid = False
    if valid: print(f"VERIFIED: {f}"); return 0
    print(f"INVALID: signature does not match {f}"); return 1

def cmd_log(a):
    p = Path(LOG_FILE)
    if not p.exists(): print("No audit log."); return 0
    for i, line in enumerate(p.read_text().strip().split("\n"), 1):
        if not line.strip(): continue
        e = json.loads(line)
        print(f"[{i}] {e.get('timestamp','?')[:19]} {e.get('action','?'):10s} {e.get('file','?')}")
        print(f"    hash: {e.get('entry_hash','?')[:24]}...")
    return 0

def cmd_audit_log(a):
    return 0 if verify_chain() else 1

def cmd_attribute(a):
    token = {"version":"1.0","human_author":a.human,"ai_agent":a.agent,
             "task_scope":a.task,"created_at":datetime.now(timezone.utc).isoformat()}
    if a.file:
        f = Path(a.file)
        if f.exists():
            token["output_hash"] = hash_file(f); token["output_file"] = str(f)
    else:
        token["output_hash"] = a.output_hash or "0" * 64
    Path(a.output).write_text(json.dumps(token, indent=2, sort_keys=True))
    append_to_log({"action":"attribute","file":a.file or "none",
                   "hash":token["output_hash"],"human":a.human,"agent":a.agent})
    print(f"Attestation: {a.output}")
    print(f"Human:  {a.human}\nAgent:  {a.agent}\nTask:   {a.task}\nHash:   {token['output_hash']}")
    return 0

def cmd_stamp(a):
    f = Path(a.file)
    if not f.exists(): print(f"ERROR: {f} not found"); return 1
    r = subprocess.run(["ots", "stamp", str(f)], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ERROR: {r.stderr}\nSolución: pkg install opentimestamps-client (Termux)"); return 1
    print(f"Stamped: {f}\nOTS:     {f}.ots\nEspera 1-6h, luego: arkhe-auth upgrade {f}.ots")
    return 0

def cmd_upgrade(a):
    f = Path(a.file)
    if not f.exists(): print(f"ERROR: {f} not found"); return 1
    r = subprocess.run(["ots", "upgrade", str(f)], capture_output=True, text=True)
    print(r.stdout or r.stderr); return 0 if r.returncode == 0 else 1

def cmd_ots_verify(a):
    r = subprocess.run(["ots", "verify", a.ots], capture_output=True, text=True)
    print(r.stdout or r.stderr); return 0 if r.returncode == 0 else 1

def main():
    p = argparse.ArgumentParser(prog="arkhe-auth",
        description="Post-Quantum Human-AI Attribution Protocol")
    p.add_argument("--version", action="version", version=f"arkhe-auth {VERSION}")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("version").set_defaults(func=cmd_version)
    sub.add_parser("demo").set_defaults(func=cmd_demo)

    sp = sub.add_parser("sign")
    sp.add_argument("file"); sp.add_argument("--key", default="arkhe-key.pem")
    sp.add_argument("--pq", action="store_true", help="Use ML-DSA-87 post-quantum")
    sp.set_defaults(func=cmd_sign)

    vp = sub.add_parser("verify")
    vp.add_argument("file"); vp.add_argument("sig")
    vp.add_argument("--key", default="arkhe-key.pem")
    vp.add_argument("--pq", action="store_true")
    vp.set_defaults(func=cmd_verify)

    sub.add_parser("log").set_defaults(func=cmd_log)
    sub.add_parser("audit-log").set_defaults(func=cmd_audit_log)

    ap = sub.add_parser("attribute")
    ap.add_argument("--human", required=True)
    ap.add_argument("--agent", required=True)
    ap.add_argument("--task", required=True)
    ap.add_argument("--file"); ap.add_argument("--output-hash")
    ap.add_argument("--output", default="attestation.json")
    ap.set_defaults(func=cmd_attribute)

    stp = sub.add_parser("stamp"); stp.add_argument("file"); stp.set_defaults(func=cmd_stamp)
    up = sub.add_parser("upgrade"); up.add_argument("file"); up.set_defaults(func=cmd_upgrade)
    ov = sub.add_parser("ots-verify"); ov.add_argument("file"); ov.add_argument("ots")
    ov.set_defaults(func=cmd_ots_verify)

    args = p.parse_args()
    if not args.cmd: p.print_help(); return 0
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())
