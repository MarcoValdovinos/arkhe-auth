"""core/chain.py -- Proof chains: ordered bundles prove a workflow.

A chain links N bundles in sequence. Each link references two bundle_ids.
Tampering any bundle breaks both that bundle AND the chain.

    chain = create_chain([b1, b2, b3], workflow_id="deploy/pr-42",
                         step_names=["read", "decide", "deploy"])
    verify_chain(chain.to_dict(), offline=True)
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from core.bundle import verify_bundle

SCHEMA = "arkhe-chain/v1"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical(obj: Any) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def _sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def compute_chain_id(chain: dict) -> str:
    body = {k: v for k, v in chain.items() if k != "chain_id"}
    return _sha256_hex(_canonical(body))


@dataclass
class Chain:
    bundles: list[dict]
    links: list[dict]
    workflow_id: str = ""
    workflow_metadata: dict = field(default_factory=dict)
    created_at: str = field(default_factory=_now)
    chain_id: str = ""
    v: int = 1

    def to_dict(self) -> dict:
        return {
            "schema": SCHEMA,
            "v": self.v,
            "created_at": self.created_at,
            "workflow_id": self.workflow_id,
            "workflow_metadata": self.workflow_metadata,
            "bundles": self.bundles,
            "links": self.links,
            "chain_id": self.chain_id,
        }


def create_chain(
    bundles: list[dict],
    *,
    workflow_id: str = "",
    workflow_metadata: Optional[dict] = None,
    step_names: Optional[list[str]] = None,
) -> Chain:
    """Create a chain from ordered bundles.

    Args:
        bundles: list of bundle dicts (each must have bundle_id).
        workflow_id: optional label like "deploy/pr-42".
        workflow_metadata: optional dict for the workflow.
        step_names: optional list of step labels (same length as bundles).
    """
    if len(bundles) < 2:
        raise ValueError("chain needs at least 2 bundles")

    if step_names is None:
        step_names = [f"step-{i}" for i in range(len(bundles))]
    if len(step_names) != len(bundles):
        raise ValueError("step_names length must match bundles")

    links: list[dict] = []
    for i in range(len(bundles) - 1):
        links.append({
            "from": bundles[i]["bundle_id"],
            "to": bundles[i + 1]["bundle_id"],
            "step_name": step_names[i + 1],
            "sequence": i + 1,
        })

    chain = Chain(
        bundles=bundles,
        links=links,
        workflow_id=workflow_id,
        workflow_metadata=workflow_metadata or {},
    )
    chain.chain_id = compute_chain_id(chain.to_dict())
    return chain


@dataclass
class ChainReport:
    ok: bool = True
    checks: list[dict] = field(default_factory=list)

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            self.ok = False

    def to_dict(self) -> dict:
        return {"ok": self.ok, "checks": self.checks}


def verify_chain(chain: dict, *, offline: bool = True) -> ChainReport:
    """Verify a chain: schema + chain_id + bundles + link continuity."""
    r = ChainReport()

    if chain.get("schema") != SCHEMA:
        r.add("schema", False, f"expected {SCHEMA}, got {chain.get('schema')!r}")
        return r
    r.add("schema", True)

    expected = compute_chain_id(chain)
    actual = chain.get("chain_id", "")
    r.add("chain_id", actual == expected,
          "" if actual == expected else f"expected {expected}")

    bundles = chain.get("bundles") or []
    if len(bundles) < 2:
        r.add("bundles_count", False, f"need >=2, got {len(bundles)}")
        return r
    r.add("bundles_count", True, f"{len(bundles)}")

    for i, b in enumerate(bundles):
        rep = verify_bundle(b, check_anchors=not offline)
        r.add(f"bundle_{i}", rep.ok, "" if rep.ok else "bundle verify failed")
        # Also check that bundle_id matches what's referenced by links
        if not isinstance(b.get("bundle_id"), str):
            r.add(f"bundle_{i}_id", False, "bundle_id missing or not string")

    links = chain.get("links") or []
    if len(links) != len(bundles) - 1:
        r.add("links_count", False,
              f"expected {len(bundles) - 1}, got {len(links)}")
        return r
    r.add("links_count", True, f"{len(links)}")

    for i, link in enumerate(links):
        from_id = link.get("from")
        to_id = link.get("to")
        if from_id != bundles[i]["bundle_id"]:
            r.add(f"link_{i}_from", False,
                  f"link {i} 'from' does not match bundle {i}")
        elif to_id != bundles[i + 1]["bundle_id"]:
            r.add(f"link_{i}_to", False,
                  f"link {i} 'to' does not match bundle {i+1}")
        else:
            r.add(f"link_{i}", True, f"step {link.get('step_name', '?')}")

    return r
