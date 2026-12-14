import hashlib
import random
import string

def _random_bytes():
    n = random.randint(0, 500)
    return bytes(random.getrandbits(8) for _ in range(n))

def test_fuzz_sha256_random_bytes_never_crashes():
    for _ in range(200):
        data = _random_bytes()
        h = hashlib.sha256(data).hexdigest()
        assert len(h) == 64

def test_fuzz_sha256_random_text_never_crashes():
    for _ in range(200):
        text = "".join(random.choice(string.printable) for _ in range(random.randint(0, 200)))
        h = hashlib.sha256(text.encode(errors="ignore")).hexdigest()
        assert len(h) == 64

def test_fuzz_empty_and_edge_cases():
    for data in [b"", b"\x00", b"\xff" * 1000, "nandu".encode()]:
        assert len(hashlib.sha256(data).hexdigest()) == 64
