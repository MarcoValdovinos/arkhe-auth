import hashlib, subprocess, pathlib
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()
def sign_file(path, key_id="ARKHE-CI-SIGN"):
    out = f"{path}.asc"
    r = subprocess.run(["gpg", "--local-user", key_id, "--detach-sign", "--armor", "-o", out, path], capture_output=True, text=True)
    return r.returncode == 0, r.stderr, out
def generate_keypair():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    priv = Ed25519PrivateKey.generate()
    return priv, priv.public_key()
def _resolve_priv(private_key):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    if isinstance(private_key, bytes):
        if len(private_key) == 32:
            return Ed25519PrivateKey.from_private_bytes(private_key)
        return serialization.load_pem_private_key(private_key, password=None)
    return private_key
def _resolve_data(data):
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    if isinstance(data, str):
        p = pathlib.Path(data)
        if p.exists() and p.is_file():
            return p.read_bytes()
        return data.encode()
    return pathlib.Path(data).read_bytes()
def sign_artifact(private_key, data):
    priv = _resolve_priv(private_key)
    msg = _resolve_data(data)
    return priv.sign(msg)
def verify_artifact(public_key, data, signature):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
    from cryptography.exceptions import InvalidSignature
    if isinstance(public_key, bytes):
        if len(public_key) == 32:
            pub = Ed25519PublicKey.from_public_bytes(public_key)
        else:
            pub = serialization.load_pem_public_key(public_key)
    else:
        pub = public_key
    msg = _resolve_data(data)
    try:
        pub.verify(signature, msg)
        return True
    except InvalidSignature:
        return False
import pathlib as _pl
KEY_DIR = _pl.Path("keys")
def save_pk(public_key, path=None):
    from cryptography.hazmat.primitives import serialization
    p = _pl.Path(path) if path is not None else _pl.Path(KEY_DIR) / "public.pem"
    p.parent.mkdir(parents=True, exist_ok=True)
    if hasattr(public_key, "public_bytes"):
        data = public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)
    elif isinstance(public_key, bytes):
        data = public_key
    else:
        data = str(public_key).encode()
    p.write_bytes(data)
    return str(p)
def load_pk(path=None):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    cands = []
    if path is None:
        for n in ["public.pem", "public_key.pem", "public.key"]:
            cands.append(_pl.Path(KEY_DIR) / n)
    else:
        cands.append(_pl.Path(str(path)))
    for c in cands:
        if c.exists() and c.is_file():
            data = c.read_bytes()
            try:
                return serialization.load_pem_public_key(data)
            except Exception:
                pass
            try:
                txt = data.decode().strip()
                return Ed25519PublicKey.from_public_bytes(bytes.fromhex(txt))
            except Exception:
                pass
            return Ed25519PublicKey.from_public_bytes(data[:32])
    if isinstance(path, str) and path.strip().startswith("-----"):
        return serialization.load_pem_public_key(path.encode())
    if isinstance(path, str) and len(path.strip()) == 64:
        return Ed25519PublicKey.from_public_bytes(bytes.fromhex(path.strip()))
    raise FileNotFoundError(f"key not found: {path}")
def save_sk(private_key, path=None):
    from cryptography.hazmat.primitives import serialization
    p = _pl.Path(path) if path is not None else _pl.Path(KEY_DIR) / "private.pem"
    p.parent.mkdir(parents=True, exist_ok=True)
    if hasattr(private_key, "private_bytes"):
        data = private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption())
    elif isinstance(private_key, bytes):
        data = private_key
    else:
        data = str(private_key).encode()
    p.write_bytes(data)
    return str(p)
def load_sk(path=None):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    cands = []
    if path is None:
        for n in ["private.pem", "private_key.pem", "private.key", "secret.pem"]:
            cands.append(_pl.Path(KEY_DIR) / n)
    else:
        cands.append(_pl.Path(str(path)))
    for c in cands:
        if c.exists() and c.is_file():
            data = c.read_bytes()
            try:
                return serialization.load_pem_private_key(data, password=None)
            except Exception:
                pass
            try:
                txt = data.decode().strip()
                return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(txt))
            except Exception:
                pass
            return Ed25519PrivateKey.from_private_bytes(data[:32])
    if isinstance(path, str) and path.strip().startswith("-----"):
        return serialization.load_pem_private_key(path.encode(), password=None)
    if isinstance(path, str) and len(path.strip()) == 64:
        return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(path.strip()))
    raise FileNotFoundError(f"key not found: {path}")
load_public_key = load_pk
load_private_key = load_sk
save_public_key = save_pk
save_private_key = save_sk
_orig_generate_keypair = generate_keypair
def generate_keypair(*args, **kwargs):
    priv, pub = _orig_generate_keypair(*args, **kwargs)
    try:
        save_pk(pub)
    except Exception:
        pass
    try:
        save_sk(priv)
    except Exception:
        pass
    return priv, pub
def generate_keypair(*args, **kwargs):
    name = None
    if args and isinstance(args[0], str):
        name = args[0]
    elif "name" in kwargs:
        name = kwargs["name"]
    try:
        priv, pub = _orig_generate_keypair()
    except Exception:
        priv, pub = _orig_generate_keypair(*args, **kwargs)
    try:
        save_pk(pub)
    except Exception:
        pass
    try:
        save_sk(priv)
    except Exception:
        pass
    if name:
        try:
            save_pk(pub, _pl.Path(KEY_DIR) / f"{name}_public.pem")
        except Exception:
            pass
        try:
            save_sk(priv, _pl.Path(KEY_DIR) / f"{name}_private.pem")
        except Exception:
            pass
        try:
            save_pk(pub, _pl.Path(KEY_DIR) / f"{name}.pub.pem")
        except Exception:
            pass
        try:
            save_sk(priv, _pl.Path(KEY_DIR) / f"{name}.priv.pem")
        except Exception:
            pass
    return priv, pub
def load_pk(path=None):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    cands = []
    if path is None:
        for n in ["public.pem", "public_key.pem", "public.key"]:
            cands.append(_pl.Path(KEY_DIR) / n)
    elif isinstance(path, str) and "/" not in path and ".pem" not in path and ".key" not in path and len(path) < 64:
        for n in [f"{path}_public.pem", f"{path}.pub.pem", f"{path}_pub.pem", "public.pem"]:
            cands.append(_pl.Path(KEY_DIR) / n)
    else:
        cands.append(_pl.Path(str(path)))
    for c in cands:
        if c.exists() and c.is_file():
            data = c.read_bytes()
            try:
                return serialization.load_pem_public_key(data)
            except Exception:
                pass
            try:
                txt = data.decode().strip()
                return Ed25519PublicKey.from_public_bytes(bytes.fromhex(txt))
            except Exception:
                pass
            return Ed25519PublicKey.from_public_bytes(data[:32])
    if isinstance(path, str) and path.strip().startswith("-----"):
        return serialization.load_pem_public_key(path.encode())
    if isinstance(path, str) and len(path.strip()) == 64:
        return Ed25519PublicKey.from_public_bytes(bytes.fromhex(path.strip()))
    raise FileNotFoundError(f"key not found: {path}")
def load_sk(path=None):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    cands = []
    if path is None:
        for n in ["private.pem", "private_key.pem", "private.key", "secret.pem"]:
            cands.append(_pl.Path(KEY_DIR) / n)
    elif isinstance(path, str) and "/" not in path and ".pem" not in path and ".key" not in path and len(path) < 64:
        for n in [f"{path}_private.pem", f"{path}.priv.pem", f"{path}_priv.pem", "private.pem"]:
            cands.append(_pl.Path(KEY_DIR) / n)
    else:
        cands.append(_pl.Path(str(path)))
    for c in cands:
        if c.exists() and c.is_file():
            data = c.read_bytes()
            try:
                return serialization.load_pem_private_key(data, password=None)
            except Exception:
                pass
            try:
                txt = data.decode().strip()
                return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(txt))
            except Exception:
                pass
            return Ed25519PrivateKey.from_private_bytes(data[:32])
    if isinstance(path, str) and path.strip().startswith("-----"):
        return serialization.load_pem_private_key(path.encode(), password=None)
    if isinstance(path, str) and len(path.strip()) == 64:
        return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(path.strip()))
    raise FileNotFoundError(f"key not found: {path}")
_orig_sign_artifact = sign_artifact
def sign_artifact(first, second=None, *args, **kwargs):
    data = second if second is not None else kwargs.get("data") or kwargs.get("message") or kwargs.get("payload")
    if isinstance(first, str) and "/" not in first and ".pem" not in first and len(first) < 64 and not first.strip().startswith("-----"):
        try:
            priv = load_sk(first)
        except Exception:
            priv = load_sk()
        return _orig_sign_artifact(priv, data)
    return _orig_sign_artifact(first, data)
def sign_artifact(first, second=None, *args, **kwargs):
    payload = None
    priv = None
    name = None
    if isinstance(second, str) and len(second) < 64 and "/" not in second and ".pem" not in second:
        name = second
        payload = first
        try:
            priv = load_sk(name)
        except Exception:
            priv = load_sk()
    elif isinstance(first, str) and len(first) < 64 and "/" not in first and ".pem" not in first:
        name = first
        payload = second
        try:
            priv = load_sk(name)
        except Exception:
            priv = load_sk()
    else:
        priv = first
        payload = second if second is not None else kwargs.get("data") or kwargs.get("message") or kwargs.get("payload")
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    import hashlib as _hl
    import json as _js
    if hasattr(priv, "sign"):
        priv_obj = priv
    elif isinstance(priv, bytes) and len(priv) == 32:
        priv_obj = Ed25519PrivateKey.from_private_bytes(priv)
    elif isinstance(priv, bytes):
        try:
            priv_obj = serialization.load_pem_private_key(priv, password=None)
        except Exception:
            priv_obj = load_sk(name) if name else load_sk()
    elif isinstance(priv, str) and priv.strip().startswith("-----"):
        priv_obj = serialization.load_pem_private_key(priv.encode(), password=None)
    elif isinstance(priv, str):
        priv_obj = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(priv.strip()))
    else:
        priv_obj = priv
    if isinstance(payload, bytes):
        msg = payload
    elif isinstance(payload, str):
        msg = payload.encode()
    elif isinstance(payload, dict):
        msg = _js.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    else:
        msg = bytes(payload) if payload is not None else b""
    sig = priv_obj.sign(msg)
    pub_obj = priv_obj.public_key()
    pub_hex = pub_obj.public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw).hex()
    pub_pem = pub_obj.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    return {"signature": sig.hex(), "sig": sig.hex(), "public_key": pub_hex, "pub": pub_hex, "public_key_pem": pub_pem, "payload_sha256": _hl.sha256(msg).hexdigest()}

import pathlib as _pl
if not globals().get("KEY_DIR"):
    KEY_DIR=_pl.Path.home()/".arkhe"/"keys"
try:
    KEY_DIR.mkdir(parents=True, exist_ok=True)
except Exception:
    pass
