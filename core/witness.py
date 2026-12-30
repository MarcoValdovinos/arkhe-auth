"""core/witness.py -- Witness attestations for receipts.

A witness is an independent party that signs "I saw receipt X at time T".
Multiple witnesses = decentralized temporal proof, no blockchain needed.

Inspired by Certificate Transparency (logs sign) and Sigstore witnesses,
applied to AI agent actions.
"""
from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)
from cryptography.hazmat.primitives import serialization

SCHEMA = "arkhe-witness/v1"

_FIELDS = (
    "v", "witness_id", "witness_key_id",
    "receipt_id", "witnessed_at", "note",
)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical(obj: dict) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def key_id(pub: Ed25519PublicKey) -> str:
    raw = pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return hashlib.sha256(raw).hexdigest()[:16]


@dataclass
class WitnessAttestation:
    """Signed statement: 'I saw receipt_id at witnessed_at'."""
    witness_id: str
    witness_key_id: str
    receipt_id: str
    witnessed_at: str
    note: str = ""
    signature: str = ""
    v: int = 1

    def signed_body(self) -> dict:
        return {k: getattr(self, k) for k in _FIELDS}

    def to_dict(self) -> dict:
        d = self.signed_body()
        d["signature"] = self.signature
        return d


def witness_receipt(
    priv: Ed25519PrivateKey,
    witness_id: str,
    receipt_id: str,
    *,
    note: str = "",
    witnessed_at: Optional[str] = None,
) -> WitnessAttestation:
    """Sign an attestation for a receipt id."""
    pub = priv.public_key()
    a = WitnessAttestation(
        witness_id=witness_id,
        witness_key_id=key_id(pub),
        receipt_id=receipt_id,
        witnessed_at=witnessed_at or _now(),
        note=note,
    )
    a.signature = base64.b64encode(priv.sign(_canonical(a.signed_body()))).decode()
    return a


def verify_witness(att: dict, pub: Ed25519PublicKey) -> tuple[bool, str]:
    """Verify a witness attestation. Fail-closed."""
    if not isinstance(att, dict):
        return False, "att must be dict"
    for k in _FIELDS:
        if k not in att:
            return False, f"missing {k}"
    if att["witness_key_id"] != key_id(pub):
        return False, "witness_key_id does not match pubkey"
    sig_b64 = att.get("signature") or ""
    if not sig_b64:
        return False, "missing signature"
    try:
        sig = base64.b64decode(sig_b64, validate=True)
    except Exception as e:
        return False, f"bad base64: {e}"
    try:
        pub.verify(sig, _canonical({k: att[k] for k in _FIELDS}))
    except InvalidSignature:
        return False, "witness signature invalid"
    except Exception as e:
        return False, f"verify error: {e}"
    return True, ""
