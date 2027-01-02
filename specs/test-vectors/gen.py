"""Generate deterministic ARP-1 test vectors."""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import sign_action, key_id_from_pubkey
from core.witness import witness_receipt
from core.bundle import create_bundle, recompute_bundle_id
from core.chain import create_chain

ACTOR_SEED = bytes([0x01] * 32)
WITNESS_SEED = bytes([0x02] * 32)
WITNESS2_SEED = bytes([0x03] * 32)


def _priv(seed):
    return Ed25519PrivateKey.from_private_bytes(seed)


def _pub_pem(priv):
    return priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def gen_receipts():
    actor = _priv(ACTOR_SEED)
    pub_id = key_id_from_pubkey(actor.public_key())
    vectors = []

    r1 = sign_action(actor, "test-actor", "read", {"file": "README.md"},
                     at="2026-12-31T00:00:00Z")
    vectors.append({
        "name": "receipt-basic",
        "description": "Single receipt, one data field",
        "input": {
            "actor_seed_hex": ACTOR_SEED.hex(),
            "actor": "test-actor",
            "action": "read",
            "data": {"file": "README.md"},
            "at": "2026-12-31T00:00:00Z",
            "previous_receipt": None,
        },
        "output": {
            "id": r1.id,
            "actor_key_id": pub_id,
            "signature_ed25519": r1.signature_ed25519,
        },
        "verify": {"ok": True, "reason": ""},
    })

    r2 = sign_action(actor, "test-actor", "deploy", {"sha": "abc123"},
                     previous_receipt=r1.id,
                     at="2026-12-31T00:00:01Z")
    vectors.append({
        "name": "receipt-chained",
        "description": "Receipt with previous_receipt set",
        "input": {
            "actor_seed_hex": ACTOR_SEED.hex(),
            "actor": "test-actor",
            "action": "deploy",
            "data": {"sha": "abc123"},
            "at": "2026-12-31T00:00:01Z",
            "previous_receipt": r1.id,
        },
        "output": {
            "id": r2.id,
            "actor_key_id": pub_id,
            "signature_ed25519": r2.signature_ed25519,
        },
        "verify": {"ok": True, "reason": ""},
    })

    tampered = r1.to_dict()
    tampered["data"]["file"] = "EVIL.md"
    vectors.append({
        "name": "receipt-tampered-data",
        "description": "Data modified after signing — verify must fail",
        "input": tampered,
        "verify": {"ok": False, "reason_contains": "id mismatch"},
    })

    bad_sig = r1.to_dict()
    sig_bytes = bytearray(base64.b64decode(bad_sig["signature_ed25519"]))
    sig_bytes[0] ^= 0xFF
    bad_sig["signature_ed25519"] = base64.b64encode(bytes(sig_bytes)).decode()
    vectors.append({
        "name": "receipt-tampered-sig",
        "description": "Signature byte flipped — verify must fail",
        "input": bad_sig,
        "verify": {"ok": False, "reason_contains": "signature"},
    })

    return vectors


def gen_bundles():
    actor = _priv(ACTOR_SEED)
    witness = _priv(WITNESS_SEED)
    witness2 = _priv(WITNESS2_SEED)

    r = sign_action(actor, "test-actor", "deploy", {"target": "production"},
                    at="2026-12-31T00:00:00Z")
    bundle = create_bundle(r.to_dict(), _pub_pem(actor))
    vectors = []

    vectors.append({
        "name": "bundle-basic",
        "description": "Bundle with 1 receipt, no witnesses",
        "input": bundle,
        "verify": {"ok": True},
    })

    b2 = json.loads(json.dumps(bundle))
    for wid, wpriv in [("witness-1", witness), ("witness-2", witness2)]:
        att = witness_receipt(wpriv, wid, r.id).to_dict()
        att["witness_pubkey_pem"] = _pub_pem(wpriv)
        b2["witnesses"].append(att)
    b2["bundle_id"] = recompute_bundle_id(b2)
    vectors.append({
        "name": "bundle-2-witnesses",
        "description": "Bundle with 2 witnesses",
        "input": b2,
        "verify": {"ok": True},
    })

    b3 = json.loads(json.dumps(bundle))
    b3["receipt"]["data"]["target"] = "staging"
    vectors.append({
        "name": "bundle-tampered-receipt",
        "description": "Receipt data changed — must fail",
        "input": b3,
        "verify": {"ok": False},
    })

    return vectors


def gen_chains():
    import copy
    actor = _priv(ACTOR_SEED)
    steps = [
        ("read",   {"file": "config.yaml"}),
        ("decide", {"action": "deploy"}),
        ("deploy", {"target": "production"}),
    ]
    bundles = []
    for i, (action, data) in enumerate(steps):
        r = sign_action(actor, "test-actor", action, data,
                        at=f"2026-12-31T00:00:0{i}Z")
        bundles.append(create_bundle(r.to_dict(), _pub_pem(actor)))

    chain = create_chain(bundles, workflow_id="test-workflow",
                         step_names=[s[0] for s in steps])
    chain_dict = chain.to_dict()

    vectors = []
    vectors.append({
        "name": "chain-3-valid",
        "description": "Chain of 3 bundles, all valid",
        "input": chain_dict,
        "verify": {"ok": True},
    })

    t = copy.deepcopy(chain_dict)
    t["bundles"][1]["receipt"]["data"]["action"] = "NOOP"
    vectors.append({
        "name": "chain-tampered-middle",
        "description": "Middle bundle receipt data changed — must fail",
        "input": t,
        "verify": {"ok": False},
    })

    reord = copy.deepcopy(chain_dict)
    reord["bundles"] = [reord["bundles"][0], reord["bundles"][2], reord["bundles"][1]]
    vectors.append({
        "name": "chain-reordered",
        "description": "Bundles reordered — chain_id and links fail",
        "input": reord,
        "verify": {"ok": False},
    })

    bl = copy.deepcopy(chain_dict)
    bl["links"][0]["from"] = "0" * 64
    vectors.append({
        "name": "chain-broken-link",
        "description": "Link from field tampered — must fail",
        "input": bl,
        "verify": {"ok": False},
    })

    return vectors


def main():
    out = Path(__file__).resolve().parent
    receipts = gen_receipts()
    (out / "receipts.json").write_text(
        json.dumps({"arp": 1, "type": "receipt", "vectors": receipts}, indent=2) + "\n"
    )
    print(f"receipts.json: {len(receipts)} vectors")

    bundles = gen_bundles()
    (out / "bundles.json").write_text(
        json.dumps({"arp": 1, "type": "bundle", "vectors": bundles}, indent=2) + "\n"
    )
    print(f"bundles.json: {len(bundles)} vectors")

    chains = gen_chains()
    (out / "chains.json").write_text(
        json.dumps({"arp": 1, "type": "chain", "vectors": chains}, indent=2) + "\n"
    )
    print(f"chains.json: {len(chains)} vectors")
    print("All vectors generated.")


if __name__ == "__main__":
    main()
