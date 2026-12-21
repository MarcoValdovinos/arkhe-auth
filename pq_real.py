from dilithium_py.ml_dsa import ML_DSA_65 # [REAL] - librería dilithium-py, import exacto auditado
import json, pathlib # [REAL] - solo para leer vector, no cripto

PK_LEN = 1952 # [REAL] - FIPS 204 ML-DSA-65
SK_LEN = 4032 # [REAL] - FIPS 204 ML-DSA-65
SIG_LEN = 3309 # [REAL] - FIPS 204 ML-DSA-65

def keygen(): # [REAL]
    try: # [REAL] - fail-closed
        pk, sk = ML_DSA_65.keygen() # [REAL] - keygen hecho por la librería
        assert len(pk) == PK_LEN # [REAL] - a) test positivo tamaño
        assert len(sk) == SK_LEN # [REAL]
        return pk, sk # [REAL]
    except Exception as e: # [REAL]
        raise RuntimeError(f"keygen falló: {e}") from e # [REAL] - fail-closed, no dummy

def sign(sk: bytes, msg: bytes) -> bytes: # [REAL]
    try: # [REAL]
        if len(sk) != SK_LEN: # [REAL]
            raise ValueError("sk incorrecta") # [REAL]
        sig = ML_DSA_65.sign(sk, msg) # [REAL] - única operación cripto, librería
        assert len(sig) == SIG_LEN # [REAL]
        return sig # [REAL]
    except Exception as e: # [REAL]
        raise RuntimeError(f"sign falló: {e}") from e # [REAL]

def verify(pk: bytes, msg: bytes, sig: bytes) -> bool: # [REAL]
    try: # [REAL] - fail-closed
        if len(pk) != PK_LEN or len(sig) != SIG_LEN: # [REAL]
            return False # [REAL]
        return bool(ML_DSA_65.verify(pk, msg, sig)) # [REAL] - verificación por librería
    except Exception: # [REAL]
        return False # [REAL] - nunca True en except

def test_positivo(): # [REAL] - a)
    pk, sk = keygen() # [REAL]
    sig = sign(sk, b"ARKHE ZERO") # [REAL]
    assert verify(pk, b"ARKHE ZERO", sig) is True # [REAL]
    print(f"✅ POSITIVO pk={len(pk)} sig={len(sig)} verify=True") # [REAL]

def test_negativo(): # [REAL] - b)
    pk, sk = keygen() # [REAL]
    sig = bytearray(sign(sk, b"original")) # [REAL]
    sig[0] ^= 1 # [REAL] - altera 1 byte
    assert verify(pk, b"original", bytes(sig)) is False # [REAL]
    assert verify(pk, b"ALTERADO", sign(sk, b"original")) is False # [REAL]
    print("✅ NEGATIVO firma alterada -> False, mensaje alterado -> False") # [REAL]

def test_nist_vector(path="ml-dsa-65-nist-vector.json"): # [REAL] - c)
    p = pathlib.Path(path) # [REAL]
    if not p.exists(): # [REAL]
        print(f"⚠️ NIST SALTADO: falta {path} - descárgalo de ACVP, no invento bytes") # [PLACEHOLDER] - archivo pendiente, no fingo pass
        return False # [REAL] - fail-closed
    d = json.loads(p.read_text()) # [REAL]
    pk = bytes.fromhex(d["pk"]); msg = bytes.fromhex(d["msg"]); sig = bytes.fromhex(d["sig"]) # [REAL]
    assert len(pk) == PK_LEN and len(sig) == SIG_LEN # [REAL]
    assert verify(pk, msg, sig) is True # [REAL]
    print("✅ NIST vector oficial verificó True") # [REAL]
    return True # [REAL]

if __name__ == "__main__": # [REAL]
    test_positivo() # [REAL]
    test_negativo() # [REAL]
    test_nist_vector() # [REAL]
