#!/bin/sh
# build.sh <pro dir (Blender heroes, only read)> <dir with node_modules three+esbuild> <python> <id> [<id> ...] : detailed heroes -> match/<id>_match.glb (about 25 s each)
# python needs: numpy scipy scikit-image fast-simplification trimesh embreex xatlas pillow
set -e; PRO=$(cd "$1" && pwd); JS=$(cd "$2" && pwd); PY=$3; shift 3; cd "$(dirname "$0")"; W=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
NODE_PATH=$JS/node_modules "$JS/node_modules/.bin/esbuild" ../stone_match_moves.js --bundle --platform=node --outfile="$W/moves.js" --log-level=error; node "$W/moves.js" "$W/moves.json"
for k in "$@"; do "$PY" "$PRO/hull_parts.py" "$W" "$k"; "$PY" hero_match.py "$PRO" "$W/hull_$k.pkl" "$W/moves.json" "$W/${k}_match.glb"; cp "$W/${k}_match.glb" .; done; rm -r "$W"
