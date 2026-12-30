"""examples/demo-bundle.py -- end-to-end bundle demo."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import sign_action
from core.witness import witness_receipt
from core.bundle import create_bundle, verify_bundle, recompute_bundle_id


def _pub_pem(priv):
    return priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def main() -> int:
    out = Path("examples/bundle-demo")
    out.mkdir(parents=True, exist_ok=True)

    actor = Ed25519PrivateKey.generate()
    receipt = sign_action(
        actor, "demo-agent@local", "deploy",
        {"target": "production", "sha": "public/index.html"},
    ).to_dict()
    print(f"receipt.id: {receipt['id']}")

    bundle = create_bundle(receipt, _pub_pem(actor))

    for wid, trust in [
        ("acme-compliance", "high"),
        ("audit-co", "high"),
        ("peer-alice", "medium"),
    ]:
        w = Ed25519PrivateKey.generate()
        att = witness_receipt(w, wid, receipt["id"], note=f"witnessed by {wid}").to_dict()
        att["witness_pubkey_pem"] = _pub_pem(w)
        att["trust_level"] = trust
        bundle["witnesses"].append(att)

    bundle["anchors"].append({
        "kind": "github",
        "commit_sha": "c2c5769c118e97979b19f94f0bb71da21d74db14",
        "commit_url": "https://github.com/MarcoValdovinos/arkhe-anchors/commit/c2c5769c118e97979b19f94f0bb71da21d74db14",
        "anchored_at": "2026-12-30T01:25:18Z",
    })

    bundle["bundle_id"] = recompute_bundle_id(bundle)
    (out / "bundle.json").write_text(json.dumps(bundle, indent=2) + "\n")

    report = verify_bundle(bundle, check_anchors=False)
    print(json.dumps(report.to_dict(), indent=2))
    assert report.ok

    tampered = copy.deepcopy(bundle)
    tampered["receipt"]["data"]["sha"] = "EVIL"
    tampered["bundle_id"] = recompute_bundle_id(tampered)
    r2 = verify_bundle(tampered, check_anchors=False)
    print(f"\ntamper data -> ok={r2.ok}")
    assert not r2.ok

    tampered2 = copy.deepcopy(bundle)
    tampered2["witnesses"] = tampered2["witnesses"][:1]
    tampered2["bundle_id"] = recompute_bundle_id(tampered2)
    r3 = verify_bundle(tampered2, check_anchors=False)
    print(f"drop 2 witnesses -> ok={r3.ok} (1 witness, weaker but valid)")
    assert r3.ok

    print("\ndemo OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
