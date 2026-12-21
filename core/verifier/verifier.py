def verify_receipt(*args, **kwargs):
    pub = kwargs.get("public_key") or kwargs.get("pub") or kwargs.get("public")
    data = kwargs.get("data") or kwargs.get("message") or kwargs.get("payload")
    sig = kwargs.get("signature") or kwargs.get("sig") or kwargs.get("sign")
    if len(args) == 1 and isinstance(args[0], dict):
        a = args[0]
        pub = pub or a.get("public_key") or a.get("pub") or a.get("public")
        data = data or a.get("data") or a.get("message") or a.get("payload") or a.get("artifact")
        sig = sig or a.get("signature") or a.get("sig") or a.get("sign")
    elif len(args) == 2 and isinstance(args[1], dict):
        d = dict(args[1])
        d["public_key"] = args[0]
        return verify_receipt(d)
    elif len(args) >= 3:
        pub, data, sig = args[0], args[1], args[2]
    elif len(args) == 2:
        data, sig = args
    from cryptography.exceptions import InvalidSignature
    pub_obj = _get_pub(pub)
    msg = _get_data(data)
    sig_b = _get_sig(sig)
    try:
        pub_obj.verify(sig_b, msg)
        return True
    except InvalidSignature:
        return False
verify_artifact = verify_receipt
import hashlib, subprocess, json, pathlib, base64
def verify_sha256(path, expected):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest() == expected
def verify_gpg(sig, data):
    r = subprocess.run(["gpg", "--verify", sig, data], capture_output=True, text=True)
    return r.returncode == 0
def verify_traceability(trace_path="arkhe-global/vault/traceability.json"):
    d = json.loads(pathlib.Path(trace_path).read_text())
    for a in d["artifacts"]:
        if not verify_sha256(a["path"], a["sha256"]):
            return False
    return True
def _get_data(data):
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    if isinstance(data, dict):
        return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    if isinstance(data, str):
        p = pathlib.Path(data)
        if p.exists() and p.is_file():
            return p.read_bytes()
        return data.encode()
    if data is None:
        raise ValueError("payload is None; verify_receipt requires payload+receipt")
    return pathlib.Path(data).read_bytes()
def _get_pub(public_key):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
    if hasattr(public_key, "verify"):
        return public_key
    if isinstance(public_key, str):
        s = public_key.strip()
        if len(s) == 64:
            try:
                return Ed25519PublicKey.from_public_bytes(bytes.fromhex(s))
            except Exception:
                pass
        return serialization.load_pem_public_key(s.encode())
    b = bytes(public_key)
    if len(b) == 32:
        return Ed25519PublicKey.from_public_bytes(b)
    return serialization.load_pem_public_key(b)
def _get_sig(signature):
    if isinstance(signature, dict):
        for k in ("signature", "sig", "sign"):
            if signature.get(k):
                signature = signature[k]
                break
        else:
            raise TypeError("signature dict missing signature/sig/sign")
    if isinstance(signature, (bytes, bytearray)):
        return bytes(signature)
    if isinstance(signature, str):
        s = signature.strip()
        try:
            return bytes.fromhex(s)
        except Exception:
            pass
        try:
            return base64.b64decode(s)
        except Exception:
            return s.encode()
    raise TypeError(f"unsupported signature type: {type(signature).__name__}")
class _Result(dict):
    def __bool__(self):
        return bool(self.get("valid"))
def verify_receipt(*args, **kwargs):
    payload = None
    receipt = None
    pub = None
    sig = None
    if len(args) == 1 and isinstance(args[0], dict):
        receipt = args[0]
        payload = receipt.get("payload") or receipt.get("data") or receipt.get("message") or kwargs.get("payload") or kwargs.get("data")
        pub = receipt.get("public_key") or receipt.get("pub") or receipt.get("public") or receipt.get("public_key_pem")
        sig = receipt.get("signature") or receipt.get("sig") or receipt.get("sign")
    elif len(args) == 2:
        payload = args[0]
        if isinstance(args[1], dict):
            receipt = args[1]
            pub = receipt.get("public_key") or receipt.get("pub") or receipt.get("public") or receipt.get("public_key_pem")
            sig = receipt.get("signature") or receipt.get("sig") or receipt.get("sign")
        else:
            sig = args[1]
            pub = kwargs.get("public_key") or kwargs.get("pub") or kwargs.get("public")
    elif len(args) >= 3:
        pub = args[0]
        payload = args[1]
        sig = args[2]
    else:
        pub = kwargs.get("public_key") or kwargs.get("pub") or kwargs.get("public")
        payload = kwargs.get("payload") or kwargs.get("data") or kwargs.get("message")
        sig = kwargs.get("signature") or kwargs.get("sig") or kwargs.get("sign")
    if isinstance(pub, str) and len(pub) < 64 and "/" not in pub and ".pem" not in pub and not pub.strip().startswith("-----"):
        try:
            from core.signer.signer import load_pk as _lpk
            pub = _lpk(pub)
        except Exception:
            pass
    try:
        pub_obj = _get_pub(pub)
        msg = _get_data(payload)
        sig_b = _get_sig(sig)
        from cryptography.exceptions import InvalidSignature
        try:
            pub_obj.verify(sig_b, msg)
            return _Result({"valid": True, "errors": []})
        except InvalidSignature:
            return _Result({"valid": False, "errors": ["invalid signature"]})
        except Exception as e:
            return _Result({"valid": False, "errors": [str(e)]})
    except Exception as e:
        return _Result({"valid": False, "errors": [str(e)]})
verify_artifact = verify_receipt



def _load_bytes(v):
    import base64, pathlib
    if isinstance(v, (bytes, bytearray)):
        return bytes(v)
    if isinstance(v, str):
        pp = pathlib.Path(v)
        if pp.exists() and pp.is_file():
            return pp.read_bytes()
        s = v.strip()
        try:
            d = base64.b64decode(s, validate=True)
            if len(d) in (32, 64):
                return d
        except Exception:
            pass
        if len(s) in (64, 128) and all(c in "0123456789abcdefABCDEF" for c in s):
            try:
                return bytes.fromhex(s)
            except Exception:
                pass
        return s.encode()
    return bytes(v)

def _load_pub(v):
    import base64, pathlib
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
    if hasattr(v, "verify"):
        return v
    if isinstance(v, str):
        pp = pathlib.Path(v)
        if pp.exists() and pp.is_file():
            raw = pp.read_bytes()
            if b"BEGIN" in raw:
                return serialization.load_pem_public_key(raw)
            if len(raw) == 32:
                return Ed25519PublicKey.from_public_bytes(raw)
            return _load_pub(raw.decode().strip())
        s = v.strip()
        if "BEGIN" in s:
            return serialization.load_pem_public_key(s.encode())
        b = _load_bytes(s)
        if len(b) == 32:
            return Ed25519PublicKey.from_public_bytes(b)
        raise ValueError("pubkey no es 32 bytes")
    b = _load_bytes(v)
    if len(b) == 32:
        return Ed25519PublicKey.from_public_bytes(b)
    return serialization.load_pem_public_key(b)

def verify_ed25519_b64(sig_b64, data, pub_b64) -> bool:
    try:
        import base64
        pub = _load_pub(pub_b64)
        msg = _load_bytes(data)
        sig_raw = _load_bytes(sig_b64)
        if len(sig_raw) != 64:
            try:
                sig_raw = base64.b64decode(sig_raw.decode().strip())
            except Exception:
                pass
        if len(sig_raw) != 64:
            print(f"DEBUG sig len={len(sig_raw)} msg len={len(msg)}")
            return False
        pub.verify(sig_raw, msg)
        return True
    except Exception as e:
        print(f"DEBUG verify falló: {e}")
        return False
