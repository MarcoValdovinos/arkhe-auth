"""Tests for core.bundle."""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import sign_action
from core.witness import witness_receipt
from core.bundle import create_bundle, verify_bundle, recompute_bundle_id


def _kp():
    return Ed25519PrivateKey.generate()


def _pub_pem(priv):
    return priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def _receipt(priv):
    return sign_action(priv, "agent@test", "deploy", {"x": 1}).to_dict()


def test_bundle_basic():
    priv = _kp()
    b = create_bundle(_receipt(priv), _pub_pem(priv))
    r = verify_bundle(b)
    assert r.ok, r.to_dict()


def test_bundle_id_matches():
    priv = _kp()
    b = create_bundle(_receipt(priv), _pub_pem(priv))
    assert b["bundle_id"] == recompute_bundle_id(b)


def test_bundle_tamper_receipt():
    priv = _kp()
    b = create_bundle(_receipt(priv), _pub_pem(priv))
    b["receipt"]["data"]["x"] = 999
    r = verify_bundle(b)
    assert not r.ok
    failed = [c["name"] for c in r.checks if not c["ok"]]
    assert "bundle_id" in failed
    assert "receipt_signature" in failed


def test_bundle_with_witness():
    priv = _kp()
    b = create_bundle(_receipt(priv), _pub_pem(priv))
    w = _kp()
    att = witness_receipt(w, "org-1", b["receipt"]["id"]).to_dict()
    att["witness_pubkey_pem"] = _pub_pem(w)
    b["witnesses"].append(att)
    b["bundle_id"] = recompute_bundle_id(b)
    r = verify_bundle(b)
    assert r.ok, r.to_dict()


def test_bundle_with_anchor():
    priv = _kp()
    b = create_bundle(_receipt(priv), _pub_pem(priv))
    b["anchors"].append({
        "kind": "github",
        "commit_sha": "c2c5769c118e97979b19f94f0bb71da21d74db14",
        "commit_url": "https://github.com/MarcoValdovinos/arkhe-anchors/commit/c2c5769c118e97979b19f94f0bb71da21d74db14",
        "anchored_at": "2026-12-30T01:25:18Z",
    })
    b["bundle_id"] = recompute_bundle_id(b)
    r = verify_bundle(b)
    assert r.ok, r.to_dict()


def test_bundle_bad_schema():
    r = verify_bundle({"schema": "wrong", "v": 1})
    assert not r.ok
