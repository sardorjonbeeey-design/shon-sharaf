#!/bin/sh
# stone_match.sh <dir with node_modules/three+esbuild> <python> [work dir] : detailed Stone -> stone_match.glb (under a minute)
# python needs: numpy scipy scikit-image fast-simplification trimesh embreex xatlas pillow
set -e; cd "$(dirname "$0")"; W=${3:-$(mktemp -d)}; export PYTHONDONTWRITEBYTECODE=1
[ -f "$W/master.pkl" ] || "$2" stone_master.py 1 "$W/master.pkl"
NODE_PATH=$1/node_modules "$1/node_modules/.bin/esbuild" stone_match_moves.js --bundle --platform=node --outfile="$W/moves.js" --log-level=error; node "$W/moves.js" "$W/moves.json"
"$2" stone_match.py "$W/master.pkl" "$W/moves.json" "$W/stone_match.glb"; cp "$W/stone_match.glb" stone_match.glb
