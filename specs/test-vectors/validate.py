"""Validate implementation against ARP-1 test vectors.

Any implementation MUST pass this. Run from repo root:
    python3 specs/test-vectors/validate.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import verify_receipt, sign_action
from core.bundle import verify_bundle, recompute_bundle_id
from core.chain import verify_chain, compute_chain_id


def _load(name: str) -> dict:
    return json.loads((Path(__file__).resolve().parent / name).read_text())


def _priv(seed) -> Ed25519PrivateKey:
    if isinstance(seed, str):
        return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(seed))
    return Ed25519PrivateKey.from_private_bytes(bytes(seed))


def _pub_pem(priv) -> str:
    return priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def check_receipts():
    vs = _load("receipts.json")["vectors"]
    passed = 0
    for v in vs:
        name = v["name"]
        expected_ok = v["verify"]["ok"]
        if "output" in v:
            # reconstruct and compare
            inp = v["input"]
            priv = _priv(inp["actor_seed_hex"])
            r = sign_action(
                priv, inp["actor"], inp["action"], inp["data"],
                previous_receipt=inp["previous_receipt"],
                at=inp["at"],
            )
            assert r.id == v["output"]["id"], f"{name}: id mismatch"
            assert r.signature_ed25519 == v["output"]["signature_ed25519"], f"{name}: sig mismatch"
            assert r.actor_key_id == v["output"]["actor_key_id"], f"{name}: key_id mismatch"
            passed += 1
        else:
            # verify negative case
            inp = v["input"]
            actor = _priv("01" * 32)
            ok, reason = verify_receipt(inp, actor.public_key())
            assert not ok, f"{name}: expected fail, got ok"
            rc = v["verify"].get("reason_contains")
            if rc:
                assert rc in reason.lower(), f"{name}: reason '{reason}' missing '{rc}'"
            passed += 1
    print(f"receipts: {passed}/{len(vs)} passed")
    return passed == len(vs)


def check_bundles():
    vs = _load("bundles.json")["vectors"]
    passed = 0
    for v in vs:
        report = verify_bundle(v["input"], check_anchors=False)
        assert report.ok == v["verify"]["ok"], \
            f"{v['name']}: ok={report.ok}, expected {v['verify']['ok']}"
        passed += 1
    print(f"bundles: {passed}/{len(vs)} passed")
    return passed == len(vs)


def check_chains():
    vs = _load("chains.json")["vectors"]
    passed = 0
    for v in vs:
        report = verify_chain(v["input"], offline=True)
        assert report.ok == v["verify"]["ok"], \
            f"{v['name']}: ok={report.ok}, expected {v['verify']['ok']}"
        passed += 1
    print(f"chains: {passed}/{len(vs)} passed")
    return passed == len(vs)


def main():
    ok = all([check_receipts(), check_bundles(), check_chains()])
    print("\n" + ("ALL VECTORS PASSED" if ok else "SOME FAILED"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
