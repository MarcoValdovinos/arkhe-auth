"""Tests for api.anchor_bitcoin with mocked ots."""
from unittest.mock import patch

import pytest

from api import anchor_bitcoin as ab


def test_validate_hash_ok():
    ab._validate_hash("a" * 64)


def test_validate_hash_bad():
    with pytest.raises(ValueError):
        ab._validate_hash("a" * 63)
    with pytest.raises(ValueError):
        ab._validate_hash("z" * 64)


def test_anchor_hash_bitcoin_happy():
    fake_ots = b"\x00\x01fake-ots-content"

    def fake_run(cmd, **kw):
        # ots stamp <file>  -> create <file>.ots
        target = cmd[2]
        from pathlib import Path
        Path(target + ".ots").write_bytes(fake_ots)
        class R: returncode = 0; stdout = "stamp ok"; stderr = ""
        return R()

    with patch.object(ab, "_ots", return_value="ots"), \
         patch.object(ab.subprocess, "run", side_effect=fake_run):
        res = ab.anchor_hash_bitcoin("b" * 64)

    assert res["schema"] == ab.SCHEMA
    assert res["artifact_hash"] == "b" * 64
    assert res["ots_size"] == len(fake_ots)
    import base64
    assert base64.b64decode(res["ots_b64"]) == fake_ots


def test_anchor_hash_bitcoin_no_ots():
    with patch.object(ab, "_ots", side_effect=RuntimeError("ots missing")):
        with pytest.raises(RuntimeError, match="ots missing"):
            ab.anchor_hash_bitcoin("c" * 64)


def test_verify_bitcoin_anchor_pending():
    class R:
        returncode = 0
        stdout = "Pending confirmation in Bitcoin blockchain"
        stderr = ""

    with patch.object(ab, "_ots", return_value="ots"), \
         patch.object(ab.subprocess, "run", return_value=R()):
        res = ab.verify_bitcoin_anchor("d" * 64, "e30=")
    assert res["ok"] is True
    assert res["pending"] is True
    assert res["confirmed"] is False


def test_verify_bitcoin_anchor_confirmed():
    class R:
        returncode = 0
        stdout = "Success! Bitcoin block 123456 attests existence"
        stderr = ""

    with patch.object(ab, "_ots", return_value="ots"), \
         patch.object(ab.subprocess, "run", return_value=R()):
        res = ab.verify_bitcoin_anchor("e" * 64, "e30=")
    assert res["ok"] is True
    assert res["confirmed"] is True
    assert res["pending"] is False
