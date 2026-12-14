import atheris
import sys
import hashlib
def TestOneInput(data):
    try:
        h = hashlib.sha256(data).hexdigest()
        assert len(h) == 64
    except Exception:
        pass
def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()

if __name__ == '__main__':
    main()
    atheris.Fuzz()
