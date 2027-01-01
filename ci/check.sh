#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 tests/check.py
for source in tour/*.js portfolio/*.js; do node --check "$source"; done
python3 portfolio/setup.py
python3 tests/check_film.py
