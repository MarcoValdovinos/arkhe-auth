"""examples/demo-receipts.py -- end-to-end demo of portable receipts.

Generates a fresh Ed25519 keypair, signs 3 chained actions, verifies
the chain, then tampers with the last receipt and shows verification
fails. Writes receipts to examples/receipts-demo/ so you can inspect.
"""
from __future__ import annotations

import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import (
    sign_action,
    verify_chain,
    load_pubkey_pem,
)


def main() -> int:
    out = Path("examples/receipts-demo")
    out.mkdir(parents=True, exist_ok=True)

    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()

    (out / "demo-key.pem").write_bytes(
        priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    (out / "demo-key.pub").write_bytes(
        pub.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )

    r1 = sign_action(priv, "demo-agent@local", "read", {"file": "README.md"})
    r2 = sign_action(
        priv, "demo-agent@local", "deploy",
        {"target": "production", "sha": "abc123"},
        previous_receipt=r1.id,
    )
    r3 = sign_action(
        priv, "demo-agent@local", "notify",
        {"channel": "#deploys", "msg": "deploy ok"},
        previous_receipt=r2.id,
    )

    chain = [r1.to_dict(), r2.to_dict(), r3.to_dict()]
    for i, r in enumerate(chain, 1):
        (out / f"receipt-{i}.json").write_text(json.dumps(r, indent=2))

    print(f"3 receipts written to {out}/")

    pub_loaded = load_pubkey_pem((out / "demo-key.pub").read_bytes())
    ok, errs = verify_chain(chain, pub_loaded)
    print(f"verify_chain (original): ok={ok} errors={errs}")
    assert ok

    tampered = json.loads(json.dumps(chain))
    tampered[2]["data"]["msg"] = "deploy FAILED"
    ok2, errs2 = verify_chain(tampered, pub_loaded)
    print(f"verify_chain (tampered): ok={ok2} errors={errs2}")
    assert not ok2

    broken = json.loads(json.dumps(chain))
    broken[1]["previous_receipt"] = "0" * 64
    ok3, errs3 = verify_chain(broken, pub_loaded)
    print(f"verify_chain (broken link): ok={ok3} errors={errs3}")
    assert not ok3

    print("demo OK: all three checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
