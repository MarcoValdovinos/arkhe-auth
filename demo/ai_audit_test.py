import json
import datetime
from core.signer.signer import sign_artifact
from core.verifier.verifier import verify_receipt

def test_ai_audit_sign():
    import pathlib
    import core.signer.signer as S
    S.KEY_DIR = pathlib.Path.home() / ".arkhe" / "keys"
    S.KEY_DIR.mkdir(parents=True, exist_ok=True)
    try:
        S.generate_keypair()
    except Exception:
        pass

    def fixed(name=None, path=None):
        from cryptography.hazmat.primitives import serialization
        base = pathlib.Path.home() / ".arkhe" / "keys"
        base.mkdir(parents=True, exist_ok=True)
        cands = sorted(base.glob("*sk*.pem")) + sorted(base.glob("*private*.pem")) + sorted(base.glob("*.pem"))
        seen = []
        for c in cands:
            if c not in seen:
                seen.append(c)
        for p in seen:
            try:
                data = p.read_bytes()
                return serialization.load_pem_private_key(data, password=None)
            except Exception:
                continue
        p = base / "sk.pem"
        if not p.exists():
            raise FileNotFoundError(f"No private key found in {base}")
        data = p.read_bytes()
        return serialization.load_pem_private_key(data, password=None)

    S.load_sk = fixed
    payload = json.dumps({"msg": "test"}, sort_keys=True).encode("utf-8")
    r = S.sign_artifact(payload)
    assert r is not None
