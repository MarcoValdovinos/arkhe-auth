"""Unit tests for api/anchor.py with mocked gh."""

import base64
import json
from unittest.mock import patch

import pytest

from api import anchor


def test_validate_hash_accepts_64_hex():
    anchor._validate_hash("a" * 64)
    anchor._validate_hash("0123456789abcdef" * 4)


def test_validate_hash_rejects_short():
    with pytest.raises(ValueError):
        anchor._validate_hash("a" * 63)


def test_validate_hash_rejects_non_hex():
    with pytest.raises(ValueError):
        anchor._validate_hash("z" * 64)


def test_anchor_hash_happy_path():
    calls = []

    def fake_api(method, path, body=None):
        calls.append((method, path, body))
        if method == "GET":
            raise RuntimeError("not found")
        if method == "PUT":
            return {"commit": {"sha": "a" * 40, "html_url": "https://gh/c"}}
        raise AssertionError(f"unexpected {method} {path}")

    with patch.object(anchor, "_gh_api", fake_api):
        r = anchor.anchor_hash("b" * 64, meta={"k": "v"})

    assert r["commit_sha"] == "a" * 40
    assert r["payload"]["artifact_sha256"] == "b" * 64
    assert r["payload"]["meta"] == {"k": "v"}

    puts = [c for c in calls if c[0] == "PUT"]
    assert len(puts) == 1
    body = puts[0][2]
    assert body["branch"] == anchor.ANCHOR_BRANCH
    assert body["content"]
    # decode and check payload
    decoded = json.loads(base64.b64decode(body["content"]).decode())
    assert decoded["artifact_sha256"] == "b" * 64


def test_verify_anchor_found():
    payload = {"artifact_sha256": "c" * 64, "anchored_at": "2026-12-29T00:00:00Z"}
    content_b64 = base64.b64encode(json.dumps(payload).encode()).decode()

    def fake_api(method, path, body=None):
        if "git/trees" in path:
            return {"tree": [
                {"path": "anchors/2026-12-29/" + "c" * 64 + ".json", "type": "blob"},
                {"path": "README.md", "type": "blob"},
            ]}
        if "/contents/" in path:
            return {"content": content_b64, "encoding": "base64"}
        raise AssertionError

    with patch.object(anchor, "_gh_api", fake_api):
        assert anchor.verify_anchor("c" * 64, "d" * 40) is True


def test_verify_anchor_not_found():
    def fake_api(method, path, body=None):
        if "git/trees" in path:
            return {"tree": [{"path": "README.md", "type": "blob"}]}
        raise AssertionError

    with patch.object(anchor, "_gh_api", fake_api):
        assert anchor.verify_anchor("c" * 64, "d" * 40) is False


def test_verify_anchor_bad_commit_sha():
    assert anchor.verify_anchor("c" * 64, "short") is False
    assert anchor.verify_anchor("c" * 64, "") is False
