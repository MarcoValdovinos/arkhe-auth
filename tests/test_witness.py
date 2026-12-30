"""Tests for core.witness."""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from core.witness import witness_receipt, verify_witness, key_id


def _kp():
    priv = Ed25519PrivateKey.generate()
    return priv, priv.public_key()


def test_witness_roundtrip():
    priv, pub = _kp()
    att = witness_receipt(priv, "org-1", "a" * 64, note="hi")
    ok, err = verify_witness(att.to_dict(), pub)
    assert ok, err


def test_witness_receipt_id_tamper():
    priv, pub = _kp()
    att = witness_receipt(priv, "org-1", "a" * 64).to_dict()
    att["receipt_id"] = "b" * 64
    ok, _ = verify_witness(att, pub)
    assert not ok


def test_witness_wrong_pubkey():
    priv1, _ = _kp()
    _, pub2 = _kp()
    att = witness_receipt(priv1, "org-1", "a" * 64).to_dict()
    ok, _ = verify_witness(att, pub2)
    assert not ok


def test_witness_missing_field():
    priv, pub = _kp()
    att = witness_receipt(priv, "org-1", "a" * 64).to_dict()
    del att["receipt_id"]
    ok, _ = verify_witness(att, pub)
    assert not ok


def test_key_id_deterministic():
    _, pub = _kp()
    assert key_id(pub) == key_id(pub)
    assert len(key_id(pub)) == 16
