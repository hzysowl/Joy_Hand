#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 CAD/dual.py
python3 CAD/layout.py
python3 tests/geometry.py
