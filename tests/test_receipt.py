"""Tests for core/receipt.py"""

import base64

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from core import receipt as R


def _keypair():
    priv = Ed25519PrivateKey.generate()
    return priv, priv.public_key()


def test_sign_and_verify_single():
    priv, pub = _keypair()
    r = R.sign_action(priv, "agent-1", "deploy", {"file": "public/index.html"})
    ok, err = R.verify_receipt(r.to_dict(), pub)
    assert ok, err
    assert r.id and len(r.id) == 64
    assert r.signature_ed25519


def test_tamper_data_breaks_verify():
    priv, pub = _keypair()
    r = R.sign_action(priv, "agent-1", "deploy", {"file": "a.txt"}).to_dict()
    r["data"]["file"] = "b.txt"
    ok, err = R.verify_receipt(r, pub)
    assert not ok
    assert "id mismatch" in err or "invalid" in err


def test_tamper_signature_breaks_verify():
    priv, pub = _keypair()
    r = R.sign_action(priv, "agent-1", "deploy", {"file": "a.txt"}).to_dict()
    sig = bytearray(base64.b64decode(r["signature_ed25519"]))
    sig[0] ^= 0xFF
    r["signature_ed25519"] = base64.b64encode(bytes(sig)).decode()
    ok, err = R.verify_receipt(r, pub)
    assert not ok


def test_wrong_pubkey_breaks_verify():
    priv1, _ = _keypair()
    _, pub2 = _keypair()
    r = R.sign_action(priv1, "agent-1", "deploy", {"x": 1}).to_dict()
    ok, err = R.verify_receipt(r, pub2)
    assert not ok
    assert "actor_key_id" in err or "invalid" in err


def test_chain_of_three_valid():
    priv, pub = _keypair()
    r1 = R.sign_action(priv, "a", "start", {"n": 1})
    r2 = R.sign_action(priv, "a", "mid", {"n": 2}, previous_receipt=r1.id)
    r3 = R.sign_action(priv, "a", "end", {"n": 3}, previous_receipt=r2.id)
    ok, errs = R.verify_chain([r1.to_dict(), r2.to_dict(), r3.to_dict()], pub)
    assert ok, errs


def test_chain_break_detected():
    priv, pub = _keypair()
    r1 = R.sign_action(priv, "a", "start", {"n": 1})
    r2 = R.sign_action(priv, "a", "mid", {"n": 2}, previous_receipt=r1.id)
    r3 = R.sign_action(priv, "a", "end", {"n": 3}, previous_receipt="deadbeef" * 8)
    ok, errs = R.verify_chain([r1.to_dict(), r2.to_dict(), r3.to_dict()], pub)
    assert not ok
    assert any("chain break" in e for e in errs)


def test_pq_signature_attached():
    priv, pub = _keypair()

    def fake_pq(b: bytes) -> bytes:
        return b"pq-sig:" + b[:8]

    r = R.sign_action(priv, "a", "deploy", {"x": 1}, pq_sign=fake_pq)
    assert r.signature_ml_dsa_87
    decoded = base64.b64decode(r.signature_ml_dsa_87)
    assert decoded.startswith(b"pq-sig:")


def test_actor_key_id_matches():
    priv, pub = _keypair()
    r = R.sign_action(priv, "agent-1", "action", {})
    assert r.actor_key_id == R.key_id_from_pubkey(pub)


def test_receipt_serializes_roundtrip():
    import json
    priv, pub = _keypair()
    r = R.sign_action(priv, "agent-1", "deploy", {"k": "v"})
    as_json = json.dumps(r.to_dict())
    loaded = json.loads(as_json)
    ok, err = R.verify_receipt(loaded, pub)
    assert ok, err
