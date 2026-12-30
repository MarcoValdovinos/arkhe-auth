"""api/bundle.py -- CLI for proof bundles.

    python3 -m api.bundle create   <receipt.json> <actor.pub>  -o bundle.json
    python3 -m api.bundle witness  <bundle.json> <witness.key> --witness-id ID
    python3 -m api.bundle anchor   <bundle.json> --kind github --commit-sha X --commit-url Y --anchored-at Z
    python3 -m api.bundle verify   <bundle.json> [--offline]
    python3 -m api.bundle show     <bundle.json>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization

from core.bundle import create_bundle, recompute_bundle_id, verify_bundle
from core.receipt import load_privkey_pem, load_pubkey_pem, verify_receipt
from core.witness import witness_receipt


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text())


def _save(path: str, data: dict) -> None:
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def cmd_create(args):
    receipt = _load(args.receipt)
    bundle = create_bundle(receipt, Path(args.pubkey).read_text())
    _save(args.out, bundle)
    print(f"bundle: {args.out}")
    print(f"bundle_id: {bundle['bundle_id']}")
    print(f"receipt.id: {bundle['receipt'].get('id')}")


def cmd_witness(args):
    bundle = _load(args.bundle)
    if bundle.get("bundle_id") != recompute_bundle_id(bundle):
        print("FAIL: bundle_id mismatch before witness")
        sys.exit(1)
    try:
        actor_pub = load_pubkey_pem(bundle["actor_pubkey_pem"].encode())
    except Exception as e:
        print(f"FAIL: actor_pubkey_parse: {e}")
        sys.exit(1)
    ok, err = verify_receipt(bundle["receipt"], actor_pub)
    if not ok:
        print(f"FAIL: receipt invalid: {err}")
        sys.exit(1)

    priv = load_privkey_pem(Path(args.key).read_bytes())
    att = witness_receipt(
        priv, args.witness_id, bundle["receipt"]["id"], note=args.note or ""
    ).to_dict()
    att["witness_pubkey_pem"] = priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    if args.trust:
        att["trust_level"] = args.trust
    bundle["witnesses"].append(att)
    bundle["bundle_id"] = recompute_bundle_id(bundle)
    _save(args.bundle, bundle)
    print(f"witness added: {args.witness_id}")
    print(f"bundle_id: {bundle['bundle_id']}")


def cmd_anchor(args):
    bundle = _load(args.bundle)
    if bundle.get("bundle_id") != recompute_bundle_id(bundle):
        print("FAIL: bundle_id mismatch before anchor")
        sys.exit(1)
    bundle["anchors"].append({
        "kind": args.kind,
        "commit_sha": args.commit_sha,
        "commit_url": args.commit_url,
        "anchored_at": args.anchored_at,
    })
    bundle["bundle_id"] = recompute_bundle_id(bundle)
    _save(args.bundle, bundle)
    print(f"anchor added: {args.kind} {args.commit_sha[:8]}")
    print(f"bundle_id: {bundle['bundle_id']}")


def cmd_verify(args):
    report = verify_bundle(_load(args.bundle), check_anchors=not args.offline)
    print(json.dumps(report.to_dict(), indent=2))
    sys.exit(0 if report.ok else 1)


def cmd_show(args):
    b = _load(args.bundle)
    r = b["receipt"]
    print(f"receipt.id:  {r.get('id')}")
    print(f"actor:       {r.get('actor')}")
    print(f"action:      {r.get('action')}")
    print(f"at:          {r.get('at')}")
    print(f"witnesses:   {len(b.get('witnesses', []))}")
    for w in b.get("witnesses", []):
        print(f"  - {w.get('witness_id')} ({w.get('trust_level', 'unverified')}) {w.get('witnessed_at')}")
    print(f"anchors:     {len(b.get('anchors', []))}")
    for a in b.get("anchors", []):
        print(f"  - {a.get('kind')} {a.get('commit_sha', '')[:8]}")
    print(f"bundle_id:   {b.get('bundle_id')}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m api.bundle")
    sub = p.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("create"); pc.add_argument("receipt"); pc.add_argument("pubkey")
    pc.add_argument("--out", "-o", default="bundle.json"); pc.set_defaults(func=cmd_create)

    pw = sub.add_parser("witness"); pw.add_argument("bundle"); pw.add_argument("key")
    pw.add_argument("--witness-id", required=True); pw.add_argument("--note", default="")
    pw.add_argument("--trust", default=None); pw.set_defaults(func=cmd_witness)

    pa = sub.add_parser("anchor"); pa.add_argument("bundle")
    pa.add_argument("--kind", required=True, choices=["github", "bitcoin-ots"])
    pa.add_argument("--commit-sha", required=True); pa.add_argument("--commit-url", default="")
    pa.add_argument("--anchored-at", required=True); pa.set_defaults(func=cmd_anchor)

    pv = sub.add_parser("verify"); pv.add_argument("bundle")
    pv.add_argument("--offline", action="store_true"); pv.set_defaults(func=cmd_verify)

    ps = sub.add_parser("show"); ps.add_argument("bundle"); ps.set_defaults(func=cmd_show)

    p.parse_args(argv).func(p.parse_args(argv))


if __name__ == "__main__":
    main()
