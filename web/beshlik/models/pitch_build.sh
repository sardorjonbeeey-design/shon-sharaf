#!/bin/sh
# pitch_build.sh <dir with node_modules/three+esbuild> : stone_lite.bin (LITE=.055 hero.py 2.2) + pitch_viewer.js -> stone_pitch.html
set -e
NODE_PATH=$1/node_modules $1/node_modules/.bin/esbuild pitch_viewer.js --bundle --minify --format=iife --outfile=$1/pv.js --log-level=error
python3 - "$1" <<'P'
import base64,sys
g=base64.b64encode(open('stone_lite.bin','rb').read()).decode(); j=open(sys.argv[1]+'/pv.js').read().replace('</script','<\\/script')
open('stone_pitch.html','w').write('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Stone speed test</title><meta name="claude:search" content="Phone speed test: six or twelve light 3D Stone footballers play a small match with a frames-per-second meter."><style>
html,body{margin:0;height:100%;background:#04103a;overflow:hidden;font-family:system-ui,sans-serif;color:#fff}canvas{position:fixed;inset:0;touch-action:none}#load{position:fixed;inset:0;display:grid;place-items:center}
#m{position:fixed;top:calc(12px + env(safe-area-inset-top));left:12px;right:12px;display:flex;justify-content:space-between;align-items:center;padding:8px 14px;border-radius:12px;background:#0a1a52e6;font-variant-numeric:tabular-nums}#m b{font-size:28px}#s{font-size:24px;font-weight:700}#v{font-weight:600;font-size:14px}small{display:block;font-weight:500;opacity:.8;font-size:12px}
#c{position:fixed;left:12px;right:12px;bottom:calc(20px + env(safe-area-inset-bottom));display:flex;gap:8px;justify-content:center}button{flex:1;max-width:130px;min-height:52px;border:0;border-radius:12px;background:#22397f;color:#fff;font:600 15px system-ui}button.on{background:#ffd23f;color:#10245c}</style></head><body>
<div id="load">Loading…</div>
<div id="m"><div><b id="f">…</b> FPS<small>lowest · минимум: <span id="l">…</span></small></div><div id="s">0 : 0</div><div id="v"></div></div>
<div id="c"><button data-n="3">3 v 3<small>6 игроков</small></button><button data-n="6">6 v 6<small>12 игроков</small></button><button id="sh">Shadows<small>Тени</small></button></div>
<script>window.GLB="'''+g+'"</script><script>'+j+'</script></body></html>')
P
