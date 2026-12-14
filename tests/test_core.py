import pathlib, json
from core.signer.signer import sha256_file
from core.verifier.verifier import verify_sha256, verify_traceability
def test_sha256_traceability_file():
    h = sha256_file("arkhe-global/vault/traceability.json")
    assert h == "865f2de98edcef0857fdbd9440e68aad7a3e54b90765668de2a735d70a765800"
def test_traceability_structure():
    d = json.loads(pathlib.Path("arkhe-global/vault/traceability.json").read_text())
    assert d["manifest"] == "e8d9eac8"
    assert len(d["artifacts"]) == 3
    assert d["gobernanza"] == "51% Humano / 49% IA [PROPUESTA]"
def test_verify_sha256_local():
    assert verify_sha256("arkhe-global/vault/traceability.json", "865f2de98edcef0857fdbd9440e68aad7a3e54b90765668de2a735d70a765800")
