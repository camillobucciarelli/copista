#!/bin/sh
# Compila il sito in build/site; lo chiama il workflow Site di officina.
cd "$(dirname "$0")/../.." || exit 1
exec python3 site/build.py build/site
