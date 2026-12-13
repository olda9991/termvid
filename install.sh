#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 -m pip install --user . 2>/dev/null || python3 setup.py install --user
mkdir -p ~/.config/termvid/themes
cp -n themes/*.json ~/.config/termvid/themes/ 2>/dev/null || true
echo "Installed termvid. Run: termvid --help"
