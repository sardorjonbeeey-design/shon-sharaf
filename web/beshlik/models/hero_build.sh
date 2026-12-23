#!/bin/sh
# hero_build.sh <dir with node_modules/three+esbuild> : stone_hero.bin + hero_viewer.js -> stone_hero.html
set -e
NODE_PATH=$1/node_modules $1/node_modules/.bin/esbuild hero_viewer.js --bundle --minify --format=iife --outfile=$1/hv.js --log-level=error
python3 - "$1" <<'P'
import base64,sys
g=base64.b64encode(open('stone_hero.bin','rb').read()).decode(); j=open(sys.argv[1]+'/hv.js').read().replace('</script','<\\/script')
open('stone_hero.html','w').write('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Stone 3D</title><meta name="claude:search" content="The Stone footballer in full 3D detail: turn him, zoom in, and try the stand, picture, run, dive and block moves."><style>
html,body{margin:0;height:100%;background:#04103a;overflow:hidden;font-family:system-ui,sans-serif;color:#fff}canvas{position:fixed;inset:0;touch-action:none}#load{position:fixed;inset:0;display:grid;place-items:center}
.r{position:fixed;left:12px;right:12px;display:flex;gap:8px;justify-content:center}#a{top:calc(14px + env(safe-area-inset-top))}#c{bottom:calc(20px + env(safe-area-inset-bottom))}
button{flex:1;max-width:120px;min-height:52px;border:0;border-radius:12px;background:#22397f;color:#fff;font:600 15px system-ui}button.on{background:#ffd23f;color:#10245c}small{display:block;font-weight:500;opacity:.75;font-size:12px}#n{position:fixed;top:calc(20px + env(safe-area-inset-top));left:0;right:0;text-align:center;pointer-events:none}#n b{display:block;font-size:26px}#n span{opacity:.75}</style></head><body>
<div id="load">Loading…</div>
<div id="n"><b>Stone</b><span>Камень</span></div><div class="r" id="c"><button data-p="stand">Stand<small>Стойка</small></button><button data-p="picture">Pose<small>Поза</small></button><button data-p="run">Run<small>Бег</small></button><button data-p="dive">Dive<small>Прыжок</small></button><button data-p="block">Block<small>Блок</small></button></div>
<script>window.GLB="'''+g+'"</script><script>'+j+'</script></body></html>')
P
