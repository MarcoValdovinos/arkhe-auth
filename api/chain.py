"""api/chain.py -- CLI for proof chains.

    python3 -m api.chain create bundle1.json bundle2.json ... --out chain.json \\
        --workflow-id deploy/pr-42 --steps read,decide,deploy
    python3 -m api.chain verify chain.json [--offline]
    python3 -m api.chain show chain.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from core.chain import create_chain, verify_chain


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text())


def _save(path: str, data: dict) -> None:
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def cmd_create(args):
    bundles = [_load(p) for p in args.bundles]
    steps = args.steps.split(",") if args.steps else None
    chain = create_chain(
        bundles,
        workflow_id=args.workflow_id or "",
        step_names=steps,
    )
    _save(args.out, chain.to_dict())
    print(f"chain: {args.out}")
    print(f"chain_id: {chain.chain_id}")
    print(f"bundles: {len(bundles)}")
    print(f"workflow_id: {chain.workflow_id or '(none)'}")


def cmd_verify(args):
    chain = _load(args.chain)
    report = verify_chain(chain, offline=args.offline)
    print(json.dumps(report.to_dict(), indent=2))
    sys.exit(0 if report.ok else 1)


def cmd_show(args):
    c = _load(args.chain)
    print(f"chain_id:      {c.get('chain_id')}")
    print(f"schema:        {c.get('schema')}")
    print(f"workflow_id:   {c.get('workflow_id') or '(none)'}")
    print(f"created_at:    {c.get('created_at')}")
    print(f"bundles:       {len(c.get('bundles', []))}")
    for i, b in enumerate(c.get("bundles", [])):
        r = b.get("receipt", {})
        print(f"  [{i}] bundle {b.get('bundle_id', '?')[:12]}.. "
              f"receipt {r.get('id', '?')[:12]}.. "
              f"actor={r.get('actor')} action={r.get('action')}")
    print(f"links:         {len(c.get('links', []))}")
    for link in c.get("links", []):
        print(f"  seq {link.get('sequence')}: "
              f"{link.get('from', '')[:12]}.. -> "
              f"{link.get('to', '')[:12]}.. "
              f"step={link.get('step_name')}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m api.chain")
    sub = p.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("create")
    pc.add_argument("bundles", nargs="+")
    pc.add_argument("--out", "-o", default="chain.json")
    pc.add_argument("--workflow-id", default="")
    pc.add_argument("--steps", default="",
                    help="comma-separated step names (one per bundle)")
    pc.set_defaults(func=cmd_create)

    pv = sub.add_parser("verify")
    pv.add_argument("chain")
    pv.add_argument("--offline", action="store_true")
    pv.set_defaults(func=cmd_verify)

    ps = sub.add_parser("show")
    ps.add_argument("chain")
    ps.set_defaults(func=cmd_show)

    p.parse_args(argv).func(p.parse_args(argv))


if __name__ == "__main__":
    main()
