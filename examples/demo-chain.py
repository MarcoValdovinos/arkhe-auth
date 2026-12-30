"""examples/demo-chain.py -- end-to-end chain demo.

Simulates a 3-step agent workflow:
  1. read  -- agent reads config
  2. decide -- agent decides to deploy
  3. deploy -- agent deploys

Produces a chain. Verifies offline. Detects tampering.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import sign_action
from core.bundle import create_bundle
from core.chain import create_chain, verify_chain


def _pub_pem(priv):
    return priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def main() -> int:
    out = Path("examples/chain-demo")
    out.mkdir(parents=True, exist_ok=True)

    actor = Ed25519PrivateKey.generate()

    # 3 workflow steps
    steps = [
        ("read",   {"file": "config.yaml"}),
        ("decide", {"action": "deploy", "reason": "config valid"}),
        ("deploy", {"target": "production", "sha": "public/index.html"}),
    ]

    bundles = []
    for action, data in steps:
        r = sign_action(actor, "demo-agent@local", action, data)
        b = create_bundle(r.to_dict(), _pub_pem(actor))
        bundles.append(b)
        print(f"step {action}: bundle {b['bundle_id'][:12]}..")

    chain = create_chain(
        bundles,
        workflow_id="deploy/pr-42",
        workflow_metadata={"repo": "arkhe-auth", "demo": True},
        step_names=[s[0] for s in steps],
    )
    chain_dict = chain.to_dict()
    (out / "chain.json").write_text(json.dumps(chain_dict, indent=2) + "\n")

    print(f"\nchain_id: {chain.chain_id}")
    print(f"written: {out}/chain.json")

    report = verify_chain(chain_dict, offline=True)
    print(f"\nverify_chain (original): ok={report.ok}")
    assert report.ok

    tampered = copy.deepcopy(chain_dict)
    tampered["bundles"][2]["receipt"]["data"]["sha"] = "EVIL_FILE"
    r2 = verify_chain(tampered, offline=True)
    print(f"verify_chain (tampered bundle): ok={r2.ok}")
    assert not r2.ok

    reordered = copy.deepcopy(chain_dict)
    reordered["bundles"] = [reordered["bundles"][0], reordered["bundles"][2], reordered["bundles"][1]]
    r3 = verify_chain(reordered, offline=True)
    print(f"verify_chain (reordered): ok={r3.ok}")
    assert not r3.ok

    print("\ndemo OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
