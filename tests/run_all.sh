#!/bin/sh
# Runs every end-to-end test against the unpacked build in dist/.
set -e
cd "$(dirname "$0")/.."
EXT=dist/speed-media-2

python3 tests/vyt_test.py "$EXT"
python3 tests/speed11_test.py "$EXT"
python3 tests/speed12_test.py "$EXT"
python3 tests/live_test.py "$EXT"
