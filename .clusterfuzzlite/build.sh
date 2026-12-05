#!/bin/bash -eux
pip install -r .clusterfuzzlite/requirements-fuzz.txt
mkdir -p 
cp tests/test_fuzz.py /
