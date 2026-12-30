"""Tests for core.chain."""
import copy

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from core.receipt import sign_action
from core.bundle import create_bundle
from core.chain import create_chain, verify_chain, compute_chain_id


def _kp():
    return Ed25519PrivateKey.generate()


def _pub_pem(priv):
    return priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def _bundle(priv, action="deploy", data=None):
    r = sign_action(priv, "agent@test", action, data or {"x": 1}).to_dict()
    return create_bundle(r, _pub_pem(priv))


def _three_bundles():
    priv = _kp()
    return [_bundle(priv, "read", {"f": 1}),
            _bundle(priv, "decide", {"d": 2}),
            _bundle(priv, "deploy", {"x": 3})]


def test_chain_basic():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    r = verify_chain(chain.to_dict(), offline=True)
    assert r.ok, r.to_dict()


def test_chain_id_matches():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    assert chain.chain_id == compute_chain_id(chain.to_dict())


def test_chain_needs_two():
    priv = _kp()
    b = _bundle(priv)
    try:
        create_chain([b])
        assert False, "should have raised"
    except ValueError as e:
        assert "at least 2" in str(e)


def test_chain_with_step_names():
    bundles = _three_bundles()
    chain = create_chain(bundles, step_names=["read", "decide", "deploy"])
    assert [l["step_name"] for l in chain.links] == ["decide", "deploy"]
    r = verify_chain(chain.to_dict(), offline=True)
    assert r.ok


def test_chain_tamper_bundle():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    c = copy.deepcopy(chain.to_dict())
    c["bundles"][1]["receipt"]["data"]["d"] = 999
    r = verify_chain(c, offline=True)
    assert not r.ok
    failed_names = [ch["name"] for ch in r.checks if not ch["ok"]]
    assert "chain_id" in failed_names
    assert "bundle_1" in failed_names


def test_chain_tamper_link():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    c = copy.deepcopy(chain.to_dict())
    c["links"][0]["from"] = "0" * 64
    r = verify_chain(c, offline=True)
    assert not r.ok
    failed_names = [ch["name"] for ch in r.checks if not ch["ok"]]
    assert "chain_id" in failed_names
    assert "link_0_from" in failed_names


def test_chain_reorder_bundles():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    c = copy.deepcopy(chain.to_dict())
    c["bundles"] = [c["bundles"][0], c["bundles"][2], c["bundles"][1]]
    r = verify_chain(c, offline=True)
    assert not r.ok


def test_chain_drop_link():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    c = copy.deepcopy(chain.to_dict())
    c["links"] = c["links"][:1]
    r = verify_chain(c, offline=True)
    assert not r.ok
    failed_names = [ch["name"] for ch in r.checks if not ch["ok"]]
    assert "links_count" in failed_names


def test_chain_wrong_chain_id():
    bundles = _three_bundles()
    chain = create_chain(bundles)
    c = copy.deepcopy(chain.to_dict())
    c["chain_id"] = "0" * 64
    r = verify_chain(c, offline=True)
    assert not r.ok
    failed_names = [ch["name"] for ch in r.checks if not ch["ok"]]
    assert "chain_id" in failed_names


def test_chain_with_workflow_metadata():
    bundles = _three_bundles()
    chain = create_chain(
        bundles,
        workflow_id="deploy/pr-42",
        workflow_metadata={"pr": 42, "repo": "arkhe-auth"},
    )
    c = chain.to_dict()
    assert c["workflow_id"] == "deploy/pr-42"
    assert c["workflow_metadata"]["pr"] == 42
    r = verify_chain(c, offline=True)
    assert r.ok


def test_chain_verify_offline_with_anchor_in_bundle():
    bundles = _three_bundles()
    bundles[1]["anchors"].append({
        "kind": "github",
        "commit_sha": "c" * 40,
        "commit_url": "https://example.test/c",
        "anchored_at": "2026-12-30T00:00:00Z",
    })
    from core.bundle import recompute_bundle_id
    bundles[1]["bundle_id"] = recompute_bundle_id(bundles[1])
    chain = create_chain(bundles)
    r = verify_chain(chain.to_dict(), offline=True)
    assert r.ok, r.to_dict()
