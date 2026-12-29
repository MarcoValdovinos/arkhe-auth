"""api/anchor.py -- Anchor artifact sha256 to public GitHub commits.

Free (local): sign, verify, read your own ledger.
Toll (this module): write the anchor to a public repo -- the commit
timestamp becomes the proof, and the commit cannot be backdated
without GitHub's cooperation.

CLI:
    python -m api.anchor <sha256-hex> [meta-json]
    python -m api.anchor --verify <sha256-hex> <commit-sha>

Env:
    ARKHE_ANCHOR_REPO    default "MarcoValdovinos/arkhe-anchors"
    ARKHE_ANCHOR_BRANCH  default "main"
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any, Optional

ANCHOR_REPO = os.getenv("ARKHE_ANCHOR_REPO", "MarcoValdovinos/arkhe-anchors")
ANCHOR_BRANCH = os.getenv("ARKHE_ANCHOR_BRANCH", "main")
SCHEMA = "arkhe-anchor/v1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _gh_api(method: str, path: str, body: Optional[dict] = None) -> Any:
    """Call GitHub API via `gh` CLI. Returns parsed JSON or {} on empty."""
    if body is not None:
        result = subprocess.run(
            ["gh", "api", "-X", method, path, "--input", "-"],
            input=json.dumps(body),
            capture_output=True,
            text=True,
        )
    else:
        result = subprocess.run(
            ["gh", "api", "-X", method, path],
            capture_output=True,
            text=True,
        )
    if result.returncode != 0:
        raise RuntimeError(
            f"gh api {method} {path} failed (rc={result.returncode}):\n"
"
            f"{result.stderr.strip()}"
        )
    if not result.stdout.strip():
        return {}
    return json.loads(result.stdout)


def _validate_hash(h: str) -> None:
    if not isinstance(h, str) or len(h) != 64:
        raise ValueError("artifact_hash must be a 64-char hex sha256")
    try:
        bytes.fromhex(h)
    except ValueError as exc:
        raise ValueError(f"artifact_hash is not valid hex: {exc}") from exc


def anchor_hash(
    artifact_hash: str,
    *,
    meta: Optional[dict] = None,
    repo: str = ANCHOR_REPO,
    branch: str = ANCHOR_BRANCH,
) -> dict:
    """Anchor a sha256 to a public GitHub repo.

    Creates anchors/YYYY-MM-DD/<hash>.json and commits it on `branch`.
    Idempotent: re-anchoring the same hash on the same day updates the
    same file with a no-op commit (same content).

    Returns {commit_sha, commit_url, path, payload, created_at}.
    """
    _validate_hash(artifact_hash)

    now = _now_utc()
    date_prefix = now[:10]
    path = f"anchors/{date_prefix}/{artifact_hash}.json"

    payload = {
        "schema": SCHEMA,
        "artifact_sha256": artifact_hash,
        "anchored_at": now,
        "anchor_repo": repo,
        "anchor_branch": branch,
        "meta": meta or {},
    }
    body_b64 = base64.b64encode(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).decode()

    url = f"/repos/{repo}/contents/{path}"

    # Idempotency: if the file already exists today, update it in place.
    sha_field: Optional[str] = None
    try:
        existing = _gh_api("GET", f"{url}?ref={branch}")
        sha_field = existing.get("sha")
    except RuntimeError:
        sha_field = None

    body: dict = {
        "message": f"anchor {artifact_hash[:12]}",
        "content": body_b64,
        "branch": branch,
    }
    if sha_field:
        body["sha"] = sha_field

    try:
        resp = _gh_api("PUT", url, body)
    except RuntimeError as exc:
        msg = str(exc)
        if "404" in msg or "Not Found" in msg:
            raise RuntimeError(
                f"anchor repo {repo} does not exist. Create it once:
"
                f"  gh repo create {repo} --public
"
                f"  # then bootstrap README (see docs/recipes/anchor-to-github.md)"
            ) from exc
        raise

    commit = resp["commit"]
    return {
        "commit_sha": commit["sha"],
        "commit_url": commit["html_url"],
        "path": path,
        "payload": payload,
        "created_at": now,
    }


def verify_anchor(
    artifact_hash: str, commit_sha: str, *, repo: str = ANCHOR_REPO
) -> bool:
    """Return True if commit_sha anchors artifact_hash in repo."""
    _validate_hash(artifact_hash)
    if not commit_sha or len(commit_sha) != 40:
        return False
    try:
        tree = _gh_api("GET", f"/repos/{repo}/git/trees/{commit_sha}?recursive=1")
    except RuntimeError:
        return False

    for entry in tree.get("tree", []):
        path = entry.get("path", "")
        if not path.startswith("anchors/") or not path.endswith(".json"):
            continue
        try:
            content_resp = _gh_api(
                "GET", f"/repos/{repo}/contents/{path}?ref={commit_sha}"
            )
            decoded = base64.b64decode(content_resp["content"]).decode()
            payload = json.loads(decoded)
        except (RuntimeError, ValueError, KeyError):
            continue
        if payload.get("artifact_sha256") == artifact_hash:
            return True
    return False


def _cli(argv: list[str]) -> int:
    if not argv:
        print(
            "usage:\n"
            "  python -m api.anchor <sha256> [meta-json]\n"
            "  python -m api.anchor --verify <sha256> <commit-sha>"
        )
        return 1

    if argv[0] == "--verify":
        if len(argv) < 3:
            print("usage: python -m api.anchor --verify <sha256> <commit-sha>")
            return 1
        ok = verify_anchor(argv[1], argv[2])
        print("OK" if ok else "FAIL")
        return 0 if ok else 2

    h = argv[0]
    meta = json.loads(argv[1]) if len(argv) > 1 else None
    result = anchor_hash(h, meta=meta)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(_cli(sys.argv[1:]))
