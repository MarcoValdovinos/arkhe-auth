"""core/receipt.py -- Portable signed receipts for AI agent actions.

A receipt is a detached artifact. Unlike the ledger (server-side), a
receipt can be carried in a PR comment, a Slack alert, an email, a
JSON log line, or any other channel. Anyone holding the receipt and
the actor's public key can verify offline -- no server, no internet.

Format (JSON, canonical):
{
  "v": 1,
  "actor": "agent@org",
  "actor_key_id": "<16-hex>",
  "action": "deploy",
  "at": "2026-12-29T00:00:00Z",
  "data": {...},
  "previous_receipt": "<sha256-hex>|null",
  "id": "<sha256-hex>",
  "signature_ed25519": "<b64>",
  "signature_ml_dsa_87": "<b64>"|""
}
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Optional

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives import serialization

SCHEMA = "arkhe-receipt/v1"
_SIGNED_FIELDS = (
    "v", "actor", "actor_key_id", "action", "at", "data", "previous_receipt",
)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical(obj: dict) -> bytes:
    """Deterministic JSON bytes for signing. Never change this --
    it would break every receipt ever signed."""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def key_id_from_pubkey(pub: Ed25519PublicKey) -> str:
    """Short fingerprint of an Ed25519 public key (16 hex chars)."""
    raw = pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return sha256_hex(raw)[:16]


def load_pubkey_pem(pem_bytes: bytes) -> Ed25519PublicKey:
    pub = serialization.load_pem_public_key(pem_bytes)
    if not isinstance(pub, Ed25519PublicKey):
        raise TypeError(f"expected Ed25519 public key, got {type(pub).__name__}")
    return pub


def load_privkey_pem(pem_bytes: bytes) -> Ed25519PrivateKey:
    priv = serialization.load_pem_private_key(pem_bytes, password=None)
    if not isinstance(priv, Ed25519PrivateKey):
        raise TypeError(f"expected Ed25519 private key, got {type(priv).__name__}")
    return priv


@dataclass
class Receipt:
    """A single signed receipt. Create via `sign_action()`, don't
    construct by hand (id and signature would be empty)."""

    actor: str
    action: str
    data: dict
    at: str = field(default_factory=_now)
    previous_receipt: Optional[str] = None
    id: str = ""
    actor_key_id: str = ""
    signature_ed25519: str = ""
    signature_ml_dsa_87: str = ""
    v: int = 1

    def signed_body(self) -> dict:
        """The exact dict that gets hashed and signed.

        Returns data as a deep copy so callers can safely mutate the
        returned dict without affecting this Receipt or other dicts
        produced by to_dict(). Prevents the mutation bug where tampering
        data in one test vector silently mutated state used by others.
        """
        return {
            "v": self.v,
            "actor": self.actor,
            "actor_key_id": self.actor_key_id,
            "action": self.action,
            "at": self.at,
            "data": copy.deepcopy(self.data),
            "previous_receipt": self.previous_receipt,
        }

    def to_dict(self) -> dict:
        d = self.signed_body()
        d["id"] = self.id
        d["signature_ed25519"] = self.signature_ed25519
        d["signature_ml_dsa_87"] = self.signature_ml_dsa_87
        return d


def sign_action(
    priv: Ed25519PrivateKey,
    actor: str,
    action: str,
    data: dict,
    *,
    previous_receipt: Optional[str] = None,
    pq_sign: Optional[Callable[[bytes], bytes]] = None,
    at: Optional[str] = None,
) -> Receipt:
    """Sign an agent action into a Receipt.

    Args:
        priv: Ed25519 private key of the actor.
        actor: Human identifier (e.g. "claude-code@mymachine").
        action: Verb of what happened (e.g. "deploy", "delete", "query").
        data: Arbitrary JSON-serializable dict (what was acted on).
        previous_receipt: Hex id of the previous receipt for chaining.
        pq_sign: Optional callable(bytes) -> signature bytes for an
            additional ML-DSA-87 signature (archival strength).
        at: Optional RFC 3339 timestamp. If omitted, uses current UTC.
            Pass explicit value for deterministic test vectors.

    Returns:
        Receipt with id and signature_ed25519 filled.
    """
    if at is None:
        at = _now()
    r = Receipt(
        actor=actor,
        action=action,
        data=data,
        previous_receipt=previous_receipt,
        at=at,
        actor_key_id=key_id_from_pubkey(priv.public_key()),
    )
    body = canonical(r.signed_body())
    r.id = sha256_hex(body)
    r.signature_ed25519 = base64.b64encode(priv.sign(body)).decode()
    if pq_sign is not None:
        r.signature_ml_dsa_87 = base64.b64encode(pq_sign(body)).decode()
    return r


def verify_receipt(receipt: dict, pub: Ed25519PublicKey) -> tuple[bool, str]:
    """Verify a receipt dict against an Ed25519 public key.

    Returns (ok, reason). Empty reason on success. Fail-closed: any
    missing field or malformed input returns (False, reason).
    """
    if not isinstance(receipt, dict):
        return False, "receipt must be a dict"

    missing = [k for k in _SIGNED_FIELDS if k not in receipt]
    if missing:
        return False, f"missing fields: {missing}"

    body = {k: receipt[k] for k in _SIGNED_FIELDS}

    computed_id = sha256_hex(canonical(body))
    if receipt.get("id") != computed_id:
        return False, f"id mismatch (expected {computed_id})"

    if receipt.get("actor_key_id") != key_id_from_pubkey(pub):
        return False, "actor_key_id does not match provided pubkey"

    sig_b64 = receipt.get("signature_ed25519") or ""
    if not sig_b64:
        return False, "missing signature_ed25519"

    try:
        sig = base64.b64decode(sig_b64, validate=True)
    except Exception as e:
        return False, f"bad base64 signature: {e}"

    try:
        pub.verify(sig, canonical(body))
    except InvalidSignature:
        return False, "ed25519 signature invalid"
    except Exception as e:
        return False, f"verify error: {e}"

    return True, ""


def verify_chain(
    receipts: list[dict], pub: Ed25519PublicKey,
) -> tuple[bool, list[str]]:
    """Verify a chain of receipts.

    Each must be valid, and each must reference the previous receipt's
    id (chain break = tampering or loss).
    """
    errors: list[str] = []
    prev: Optional[str] = None
    for i, r in enumerate(receipts):
        ok, err = verify_receipt(r, pub)
        if not ok:
            errors.append(f"[{i}] {err}")
        if r.get("previous_receipt") != prev:
            errors.append(
                f"[{i}] chain break: expected {prev!r}, got {r.get('previous_receipt')!r}"
            )
        prev = r.get("id")
    return (len(errors) == 0), errors
