#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
rm -rf build dist
mkdir build dist
cp functions/*.py build/
python3 -m pip install -r functions/requirements.txt -t build --quiet
cd build
python3 -m zipfile -c ../dist/functions.zip .
echo "created dist/functions.zip"
