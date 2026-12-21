import tempfile
from pathlib import Path
from core.verifier.verifier import verify_ed25519_b64


def test_solfeggio_signature_valid():
    assert verify_ed25519_b64(
        "solfeggio.sha256.sig", "solfeggio.sha256", "arkhe-key.pub"
    ) is True


def test_tampered_data_rejected():
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(b"tampered content, not the original")
        tmp = f.name
    try:
        assert verify_ed25519_b64(
            "solfeggio.sha256.sig", tmp, "arkhe-key.pub"
        ) is False
    finally:
        Path(tmp).unlink()


def test_tampered_signature_rejected():
    with tempfile.NamedTemporaryFile(delete=False, mode="w") as f:
        f.write("A" * 88)  # wrong base64, wrong bytes
        tmp = f.name
    try:
        assert verify_ed25519_b64(tmp, "solfeggio.sha256", "arkhe-key.pub") is False
    finally:
        Path(tmp).unlink()


def test_missing_key_returns_false():
    assert verify_ed25519_b64(
        "solfeggio.sha256.sig", "solfeggio.sha256", "nope.pub"
    ) is False
