#!/bin/sh
# body_build.sh <dir with node_modules/three+esbuild> [athlete] : <stone|athlete>_body.glb + body_viewer.js -> <id>_body.html
set -e
NODE_PATH=$1/node_modules $1/node_modules/.bin/esbuild body_viewer.js --bundle --minify --format=iife --outfile=$1/bv.js --log-level=error
python3 - "$1" "${2:-stone}" <<'P'
import base64,sys
n=sys.argv[2]; A=n!='stone'
g=base64.b64encode(open(n+'_body.glb','rb').read()).decode(); j=open(sys.argv[1]+'/bv.js').read().replace('</script','<\\/script')
h=('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Stone body and skeleton</title><meta name="claude:search" content="Skeleton and body proportions of the Stone footballer in 3D, with stand, picture, run and dive poses to test the joints."><style>
html,body{margin:0;height:100%;background:#0b1a45;overflow:hidden;font-family:system-ui,sans-serif;color:#fff}canvas{position:fixed;inset:0;touch-action:none}#load{position:fixed;inset:0;display:grid;place-items:center}
.r{position:fixed;left:12px;right:12px;display:flex;gap:8px;justify-content:center}#a{top:calc(14px + env(safe-area-inset-top))}#c{bottom:calc(20px + env(safe-area-inset-bottom))}
button{flex:1;max-width:120px;min-height:46px;border:0;border-radius:12px;background:#22397f;color:#fff;font:600 15px system-ui}button.on{background:#ffd23f;color:#10245c}</style></head><body>
<div class="r" id="a"><button data-m="bones">Skeleton</button><button data-m="both">Both</button><button data-m="body">Body</button></div><div id="load">Loading…</div>
<div class="r" id="c"><button data-p="stand">Stand</button><button data-p="picture">Picture</button><button data-p="run">Run</button><button data-p="dive">Dive</button></div>
<script>'''+('window.BONES='+open(n+'_body_bones.json').read()+';' if A else '')+'window.GLB="'+g+'"</script><script>'+j+'</script></body></html>')
if A: h=h.replace('Stone body and skeleton','Iron raw body' if n=='iron' else 'Slim footballers raw body').replace('the Stone footballer','the heavy footballer Iron' if n=='iron' else 'the 8 slim footballers').replace('run and dive','run and kick').replace('data-p="dive">Dive','data-p="kick">Kick')
open(n+'_body.html','w').write(h)
P
