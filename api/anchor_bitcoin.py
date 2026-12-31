"""api/anchor_bitcoin.py -- Anchor a sha256 to Bitcoin via OpenTimestamps.

Usage:
    python3 -m api.anchor_bitcoin stamp <hash64>
    python3 -m api.anchor_bitcoin verify <hash64> <ots.b64> [--upgrade]

Requires:
    pip install opentimestamps-client
    (provides the `ots` command; stamping needs network, verifying can be offline)
"""
from __future__ import annotations

import base64
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

SCHEMA = "arkhe-bitcoin-anchor/v1"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ots() -> str:
    if not shutil.which("ots"):
        raise RuntimeError(
            "OpenTimestamps client 'ots' not found. "
            "Install: pip install opentimestamps-client"
        )
    return "ots"


def _validate_hash(h: str) -> None:
    if not isinstance(h, str) or len(h) != 64:
        raise ValueError("artifact_hash must be a 64-char hex sha256")
    try:
        bytes.fromhex(h)
    except ValueError as exc:
        raise ValueError(f"artifact_hash is not valid hex: {exc}") from exc


def anchor_hash_bitcoin(
    artifact_hash: str,
    *,
    calendar: Optional[str] = None,
    timeout: int = 120,
) -> dict:
    """Stamp a sha256 to Bitcoin via OpenTimestamps.

    Returns dict:
        schema, artifact_hash, ots_b64, ots_size, calendar, created_at
    """
    _validate_hash(artifact_hash)
    ots_bin = _ots()

    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "hash.txt"
        f.write_text(artifact_hash, encoding="utf-8")
        cmd = [ots_bin, "stamp", str(f)]
        if calendar:
            cmd += ["-c", calendar]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            raise RuntimeError(f"ots stamp failed: {r.stderr.strip()}")
        ots_path = f.with_suffix(".txt.ots")
        if not ots_path.exists():
            raise RuntimeError("ots stamp succeeded but no .ots file produced")
        ots_bytes = ots_path.read_bytes()

    return {
        "schema": SCHEMA,
        "artifact_hash": artifact_hash,
        "ots_b64": base64.b64encode(ots_bytes).decode(),
        "ots_size": len(ots_bytes),
        "calendar": calendar or "default",
        "created_at": _now(),
    }


def verify_bitcoin_anchor(
    artifact_hash: str,
    ots_b64: str,
    *,
    upgrade: bool = False,
    timeout: int = 120,
) -> dict:
    """Verify an .ots proof against a sha256.

    Returns dict:
        ok: bool (True if verification command succeeded)
        confirmed: bool (True if a Bitcoin block attestation is present)
        pending: bool (True if only calendar attestations are present)
        raw: stdout from ots
    """
    _validate_hash(artifact_hash)
    ots_bin = _ots()

    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "hash.txt"
        f.write_text(artifact_hash, encoding="utf-8")
        ots_path = f.with_suffix(".txt.ots")
        ots_path.write_bytes(base64.b64decode(ots_b64))

        if upgrade:
            subprocess.run(
                [ots_bin, "upgrade", str(ots_path)],
                capture_output=True, text=True, timeout=timeout,
            )

        r = subprocess.run(
            [ots_bin, "verify", "-f", str(f), str(ots_path)],
            capture_output=True, text=True, timeout=timeout,
        )
        out = (r.stdout or "") + (r.stderr or "")
        confirmed = "attests existence" in out
        pending = "Pending confirmation" in out and not confirmed
        return {
            "ok": r.returncode == 0,
            "confirmed": confirmed,
            "pending": pending,
            "raw": out,
        }


def inspect_bitcoin_anchor(ots_b64: str, *, timeout: int = 60) -> dict:
    """Inspect OTS proof structure without Bitcoin Core.

    Uses `ots info`, which parses the proof but does NOT verify against
    Bitcoin blocks. Useful when no Bitcoin Core node is available.
    Returns raw output + a boolean flag for whether a Bitcoin block is
    mentioned (structural, not verified).
    """
    ots_bin = _ots()
    with tempfile.TemporaryDirectory() as td:
        ots_path = Path(td) / "proof.ots"
        ots_path.write_bytes(base64.b64decode(ots_b64))
        r = subprocess.run(
            [ots_bin, "info", str(ots_path)],
            capture_output=True, text=True, timeout=timeout,
        )
        out = (r.stdout or "") + (r.stderr or "")
        return {
            "ok": r.returncode == 0,
            "has_bitcoin_attestation": "BitcoinBlockHeaderAttestation" in out,
            "has_pending_attestation": "PendingAttestation" in out,
            "raw": out,
        }


def inspect_bitcoin_anchor(ots_b64: str, *, timeout: int = 60) -> dict:
    """Inspect OTS proof structure without Bitcoin Core.

    Uses `ots info`, which parses the proof but does NOT verify against
    Bitcoin blocks. Useful when no Bitcoin Core node is available.
    Returns raw output + a boolean flag for whether a Bitcoin block is
    mentioned (structural, not verified).
    """
    ots_bin = _ots()
    with tempfile.TemporaryDirectory() as td:
        ots_path = Path(td) / "proof.ots"
        ots_path.write_bytes(base64.b64decode(ots_b64))
        r = subprocess.run(
            [ots_bin, "info", str(ots_path)],
            capture_output=True, text=True, timeout=timeout,
        )
        out = (r.stdout or "") + (r.stderr or "")
        return {
            "ok": r.returncode == 0,
            "has_bitcoin_attestation": "BitcoinBlockHeaderAttestation" in out,
            "has_pending_attestation": "PendingAttestation" in out,
            "raw": out,
        }


def _cli(argv: list[str]) -> int:
    if not argv:
        print("usage:\n  python -m api.anchor_bitcoin stamp <hash64>\n"
              "  python -m api.anchor_bitcoin verify <hash64> <ots_b64> [--upgrade]")
        return 1
    if argv[0] == "stamp":
        res = anchor_hash_bitcoin(argv[1])
        print(json.dumps(res, indent=2))
        return 0
    if argv[0] == "verify":
        if len(argv) < 3:
            print("usage: verify <hash64> <ots_b64> [--upgrade]")
            return 1
        up = "--upgrade" in argv
        res = verify_bitcoin_anchor(argv[1], argv[2], upgrade=up)
        print(json.dumps({k: v for k, v in res.items() if k != "raw"}, indent=2))
        return 0 if res["ok"] else 2
    return 1


if __name__ == "__main__":
    sys.exit(_cli(sys.argv[1:]))
