#!/bin/sh
# build.sh <pro dir of the Blender heroes> <python with bpy numpy scipy scikit-image trimesh embreex xatlas fast-simplification pillow> <empty work dir>
# stone_original.blend is only read; all changes are made in a copy, which becomes stone_game.blend + stone_game.glb (about 2 minutes)
set -e; T=$(cd "$(dirname "$0")" && pwd); D=$(dirname "$T"); M=$(cd "$D/../.." && pwd); PRO=$(cd "$1" && pwd); PY=$2; W=$(cd "$3" && pwd)/; export PYTHONDONTWRITEBYTECODE=1
[ -f "$D/stone_original.blend" ] || cat "$D"/stone_original.blend.part? > "$D/stone_original.blend"
(cd "$D" && sha256sum -c stone_original.sha256)
"$PY" "$T/extract.py" "$D/stone_original.blend" "$W" & "$PY" "$PRO/hull_parts.py" "$W" stone; wait
"$PY" "$T/body.py" "$W" "$W/hull_stone.pkl" shirt,shorts,head & "$PY" "$T/body.py" "$W" "$W/hull_stone.pkl" armR,legR,bootR; wait
cp "$T/atlas_edit.py" "$T/hemline.py" "$T/moves.py" "$W"; "$PY" "$T/bake.py" "$W" "$M"
cp "$D/stone_original.blend" "$W/copy.blend"; chmod 644 "$W/copy.blend"; "$PY" "$T/assemble.py" "$W/copy.blend" "$W" "$M" "$D"
cp "$W/stone_colour.png" "$W/stone_normal.png" "$W/stone_team_mask.png" "$W/stone_number.png" "$D/"
(cd "$D" && sha256sum -c stone_original.sha256)
