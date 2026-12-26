#!/bin/sh
# build.sh <match.html> <out folder>: the game for our own server, in parts (split.py), plus the worker and the tables
set -e; D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; cp "$D/worker.js" "$D/schema.sql" "$2/"; python3 "$D/split.py" "$1" "$2"
