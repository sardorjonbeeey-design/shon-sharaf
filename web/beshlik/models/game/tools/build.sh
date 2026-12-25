#!/bin/sh
# build.sh <pro dir of the Blender heroes> <python with bpy numpy scipy scikit-image trimesh embreex xatlas fast-simplification pillow> <work dir> <hero>
# Builds the untouched original from the Blender scripts, locks it, copies it, and makes every change in the copy (about 4 minutes, 6 GB of memory).
set -e; T=$(cd "$(dirname "$0")" && pwd); M=$(cd "$T/../.." && pwd); PRO=$(cd "$1" && pwd); PY=$2; mkdir -p "$3/$4"; W=$(cd "$3/$4" && pwd)/; K=$4; export PYTHONDONTWRITEBYTECODE=1; OUT="$T/../$K"; mkdir -p "$OUT"
if [ ! -f "$W/${K}_original.blend" ]; then "$PY" "$PRO/hull_parts.py" "$W" $K; "$PY" "$PRO/hero_full.py" "$W" $K --rig --blend "$W/${K}_original.blend"; chmod 444 "$W/${K}_original.blend"; fi
(cd "$W" && sha256sum ${K}_original.blend > before.sha256)
"$PY" "$T/extract.py" "$W/${K}_original.blend" "$W"
case $K in wind) X=,scarf;; lightning) X=,bolt;; sand) X=,tail,knot;; *) X=;; esac
rm -f "$W"body_*.pkl; "$PY" "$T/body.py" "$W" $K shirt,shorts,armR,legR,bootR$X; "$PY" "$T/body.py" "$W" $K head
"$PY" "$T/bake.py" "$W" $K "$M"
cp "$W/${K}_original.blend" "$W/copy.blend"; chmod 644 "$W/copy.blend"; "$PY" "$T/assemble.py" "$W/copy.blend" "$W" $K "$M" "$OUT"; rm "$W/copy.blend"
cp "$W"${K}_colour.png "$W"${K}_normal.png "$W"${K}_team_mask.png "$W"${K}_number.png "$OUT/"
(cd "$W" && sha256sum -c before.sha256)
