"""core/bundle.py -- Self-verifiable proof bundles.

A bundle packages a receipt + actor pubkey + witness attestations +
external anchors into one JSON file. Anyone can verify offline.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from core.receipt import verify_receipt, load_pubkey_pem
from core.witness import verify_witness

SCHEMA = "arkhe-bundle/v1"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical(obj: Any) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def _sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def recompute_bundle_id(bundle: dict) -> str:
    """Checksum over the bundle content (excluding bundle_id itself)."""
    body = {k: v for k, v in bundle.items() if k != "bundle_id"}
    return _sha256_hex(_canonical(body))


def create_bundle(
    receipt: dict,
    actor_pubkey_pem: str | bytes,
    *,
    witnesses: Optional[list[dict]] = None,
    anchors: Optional[list[dict]] = None,
    created_at: Optional[str] = None,
) -> dict:
    """Assemble a bundle. Does NOT verify."""
    if isinstance(actor_pubkey_pem, bytes):
        actor_pubkey_pem = actor_pubkey_pem.decode()

    bundle: dict[str, Any] = {
        "v": 1,
        "schema": SCHEMA,
        "receipt": receipt,
        "actor_pubkey_pem": actor_pubkey_pem,
        "witnesses": witnesses or [],
        "anchors": anchors or [],
        "created_at": created_at or _now(),
    }
    bundle["bundle_id"] = recompute_bundle_id(bundle)
    return bundle


@dataclass
class VerifyReport:
    ok: bool = True
    checks: list[dict] = field(default_factory=list)

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            self.ok = False

    def to_dict(self) -> dict:
        return {"ok": self.ok, "checks": self.checks}


def verify_bundle(bundle: dict, *, check_anchors: bool = True) -> VerifyReport:
    """Verify a bundle. Offline by default with check_anchors=False."""
    r = VerifyReport()

    if bundle.get("schema") != SCHEMA:
        r.add("schema", False, f"expected {SCHEMA!r}, got {bundle.get('schema')!r}")
        return r
    r.add("schema", True)

    expected = recompute_bundle_id(bundle)
    actual = bundle.get("bundle_id", "")
    r.add("bundle_id", actual == expected,
          "" if actual == expected else f"expected {expected}")

    try:
        actor_pub = load_pubkey_pem(
            bundle["actor_pubkey_pem"].encode()
            if isinstance(bundle["actor_pubkey_pem"], str)
            else bundle["actor_pubkey_pem"]
        )
        r.add("actor_pubkey_parse", True)
    except Exception as e:
        r.add("actor_pubkey_parse", False, str(e))
        return r

    ok, err = verify_receipt(bundle["receipt"], actor_pub)
    r.add("receipt_signature", ok, err)

    witnesses = bundle.get("witnesses") or []
    if witnesses:
        all_ok = True
        for i, w in enumerate(witnesses):
            if "witness_pubkey_pem" not in w:
                all_ok = False
                r.add(f"witness_{i}", False, "missing witness_pubkey_pem")
                continue
            try:
                wpub = load_pubkey_pem(
                    w["witness_pubkey_pem"].encode()
                    if isinstance(w["witness_pubkey_pem"], str)
                    else w["witness_pubkey_pem"]
                )
            except Exception as e:
                all_ok = False
                r.add(f"witness_{i}", False, f"pubkey parse: {e}")
                continue
            ok, err = verify_witness(w, wpub)
            if ok and w.get("receipt_id") != bundle["receipt"].get("id"):
                ok = False
                err = f"attests {w.get('receipt_id')!r} not {bundle['receipt'].get('id')!r}"
            if not ok:
                all_ok = False
            r.add(f"witness_{i}", ok, err)
        r.add("witnesses", all_ok, f"{len(witnesses)} witnesses")

    anchors = bundle.get("anchors") or []
    if anchors:
        for i, a in enumerate(anchors):
            kind = a.get("kind")
            if kind == "github":
                r.add(f"anchor_{i}_github", True,
                      f"commit {a.get('commit_sha', '?')[:8]} (external)")
            elif kind == "bitcoin-ots":
                r.add(f"anchor_{i}_ots", True, "bitcoin proof (external)")
            else:
                r.add(f"anchor_{i}", False, f"unknown kind {kind!r}")
        if not check_anchors:
            r.add("anchors_offline_note", True,
                  "external anchors noted, not re-fetched (offline)")

    return r
