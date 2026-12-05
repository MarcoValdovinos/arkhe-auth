#!/bin/bash -eux
pip install -r .clusterfuzzlite/requirements-fuzz.txt
compile_python_fuzzer tests/test_fuzz.py
