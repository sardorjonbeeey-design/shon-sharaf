#!/bin/sh
# build.sh <dir with node_modules/three+esbuild> [model] : tosh.glb + viewer.js -> tosh.html (single file)
set -e
NODE_PATH=$1/node_modules $1/node_modules/.bin/esbuild viewer.js --bundle --minify --format=iife --outfile=$1/v.js --log-level=error
python3 - "$1" "${2:-tosh}" <<'P'
import base64,sys
g=base64.b64encode(open(sys.argv[2]+'.glb','rb').read()).decode(); j=open(sys.argv[1]+'/v.js').read().replace('</script','<\\/script')
open(sys.argv[2]+'.html','w').write('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Stone 3D</title><meta name="claude:search" content="A 3D game character viewer: a stone footballer in a blue number 1 shirt standing on a glowing ring. Drag to turn him, pinch to zoom, and tap Block to see his goalkeeper move."><style>
html,body{margin:0;height:100%;background:#07164a;overflow:hidden;font-family:Montserrat,system-ui,sans-serif;color:#fff}canvas{position:fixed;inset:0;touch-action:none}
#load{position:fixed;inset:0;display:grid;place-items:center}#n{position:fixed;top:calc(22px + env(safe-area-inset-top));left:0;right:0;text-align:center;pointer-events:none}#n b{font-size:28px;display:block}#n span{opacity:.75;font-size:15px}
#b{position:fixed;bottom:calc(26px + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);border:0;border-radius:14px;padding:15px 34px;font:700 17px Montserrat,system-ui;background:#ffd23f;color:#10245c}#b:active{transform:translateX(-50%) scale(.95)}</style></head>
<body><div id="n"><b>Stone</b><span>Камень</span></div><div id="load">Loading… / Загрузка…</div><button id="b">Block / Блок</button><script>window.GLB="'''+g+'"</script><script>'+j+'</script></body></html>')
P
